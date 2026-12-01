#!/usr/bin/env bash
# Setter opp funksjonen som sender gruppeforespørsler fra kverneriet.no (Viktor 01.12.2026). Kan kjøres flere ganger.
#
#   AWS_PROFILE=kverneriet bash tools/aws/gruppeforesporsel/deploy.sh          # setter opp eller oppdaterer
#   TORR=1 AWS_PROFILE=kverneriet bash tools/aws/gruppeforesporsel/deploy.sh   # viser bare hva som ville skjedd
#
# Gjør dette i Kverneriets AWS-konto, region eu-north-1 (Stockholm):
#   1. Verifiserer kverneriet.com i Amazon SES med DKIM og legger de tre DKIM-postene (CNAME) i Route 53.
#      DMARC for kverneriet.com er streng (p=quarantine, adkim=s), så DKIM må signere for selve kverneriet.com.
#   2. Er SES-kontoen i sandkassen, verifiseres de tre book.*-adressene. Restaurantene får da en e-post fra AWS
#      med en lenke de må klikke på én gang. Ute av sandkassen trengs ikke det.
#   3. Lager en IAM-rolle som bare kan sende e-post fra kverneriet.com, og Lambda-funksjonen med en offentlig
#      Function URL som bare godtar kall fra kverneriet.no. Maks 5 samtidige kall, så den ikke kan koste noe å misbruke.
#   4. Skriver adressen til content/skjema.json, som bygget legger på skjemaet (tools/modal.py).
set -euo pipefail

PROFIL="${AWS_PROFILE:-kverneriet}"
REGION="eu-north-1"
NAVN="kverneriet-gruppeforesporsel"
DOMENE="kverneriet.com"
AVSENDER="Kverneriet nettside <ikke-svar@kverneriet.com>"
MOTTAKERE='{"majorstua":"book.major@kverneriet.com","solli":"book.solli@kverneriet.com","tonsberg":"book.tbg@kverneriet.com"}'
OPPRINNELSER="https://kverneriet.no,https://www.kverneriet.no"
MAPPE="$(cd "$(dirname "$0")" && pwd)"
ROT="$(cd "$MAPPE/../../.." && pwd)"

a() { aws --profile "$PROFIL" --region "$REGION" "$@"; }
gjor() { if [ -n "${TORR:-}" ]; then echo "  (prøvekjøring) $*"; else "$@"; fi; }

echo "== Konto"
KONTO=$(a sts get-caller-identity --query Account --output text)
echo "  $KONTO ($(a sts get-caller-identity --query Arn --output text))"

echo "== 1. SES: $DOMENE med DKIM"
if ! a sesv2 get-email-identity --email-identity "$DOMENE" >/dev/null 2>&1; then
  gjor a sesv2 create-email-identity --email-identity "$DOMENE" >/dev/null
fi
TOKENS=$(a sesv2 get-email-identity --email-identity "$DOMENE" --query 'DkimAttributes.Tokens' --output text 2>/dev/null || true)
SONE=$(aws --profile "$PROFIL" route53 list-hosted-zones-by-name --dns-name "$DOMENE." --query "HostedZones[?Name=='$DOMENE.'].Id | [0]" --output text)
echo "  Route 53-sone: $SONE"
if [ -n "$TOKENS" ] && [ "$TOKENS" != "None" ]; then
  ENDRINGER=""
  for T in $TOKENS; do
    ENDRINGER="$ENDRINGER{\"Action\":\"UPSERT\",\"ResourceRecordSet\":{\"Name\":\"$T._domainkey.$DOMENE\",\"Type\":\"CNAME\",\"TTL\":1800,\"ResourceRecords\":[{\"Value\":\"$T.dkim.amazonses.com\"}]}},"
    echo "  CNAME $T._domainkey.$DOMENE -> $T.dkim.amazonses.com"
  done
  gjor aws --profile "$PROFIL" route53 change-resource-record-sets --hosted-zone-id "$SONE" \
    --change-batch "{\"Comment\":\"DKIM for Amazon SES (gruppeforespørsler fra kverneriet.no)\",\"Changes\":[${ENDRINGER%,}]}" >/dev/null
fi
echo "  DKIM-status: $(a sesv2 get-email-identity --email-identity "$DOMENE" --query 'DkimAttributes.Status' --output text 2>/dev/null || echo ukjent) (blir SUCCESS når DNS er oppdatert, ofte innen en time)"

echo "== 2. SES-sandkassen"
PROD=$(a sesv2 get-account --query ProductionAccessEnabled --output text)
echo "  Ute av sandkassen: $PROD"
if [ "$PROD" != "True" ]; then
  for E in book.major@kverneriet.com book.solli@kverneriet.com book.tbg@kverneriet.com; do
    if ! a sesv2 get-email-identity --email-identity "$E" >/dev/null 2>&1; then
      gjor a sesv2 create-email-identity --email-identity "$E" >/dev/null
      echo "  $E: verifiseringslenke sendt (restauranten må klikke på den)"
    else
      echo "  $E: $(a sesv2 get-email-identity --email-identity "$E" --query 'VerifiedForSendingStatus' --output text)"
    fi
  done
fi

echo "== 3. IAM-rolle og Lambda"
ROLLE="$NAVN-rolle"
if ! aws --profile "$PROFIL" iam get-role --role-name "$ROLLE" >/dev/null 2>&1; then
  gjor aws --profile "$PROFIL" iam create-role --role-name "$ROLLE" \
    --assume-role-policy-document '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"lambda.amazonaws.com"},"Action":"sts:AssumeRole"}]}' >/dev/null
  [ -z "${TORR:-}" ] && sleep 10  # IAM trenger litt tid før Lambda kan bruke rollen
fi
gjor aws --profile "$PROFIL" iam put-role-policy --role-name "$ROLLE" --policy-name send-og-logg --policy-document "{
  \"Version\":\"2012-10-17\",\"Statement\":[
    {\"Effect\":\"Allow\",\"Action\":\"ses:SendEmail\",\"Resource\":\"arn:aws:ses:$REGION:$KONTO:identity/*\",
     \"Condition\":{\"StringEquals\":{\"ses:FromAddress\":\"ikke-svar@kverneriet.com\"}}},
    {\"Effect\":\"Allow\",\"Action\":[\"logs:CreateLogStream\",\"logs:PutLogEvents\"],\"Resource\":\"arn:aws:logs:$REGION:$KONTO:log-group:/aws/lambda/$NAVN:*\"}]}"
ROLLE_ARN="arn:aws:iam::$KONTO:role/$ROLLE"

# Logger uten persondata, slettes etter 30 dager
if ! a logs describe-log-groups --log-group-name-prefix "/aws/lambda/$NAVN" --query 'logGroups[0].logGroupName' --output text | grep -q "$NAVN"; then
  gjor a logs create-log-group --log-group-name "/aws/lambda/$NAVN"
fi
gjor a logs put-retention-policy --log-group-name "/aws/lambda/$NAVN" --retention-in-days 30

ZIP="$(mktemp -d)/funksjon.zip"
(cd "$MAPPE" && zip -q "$ZIP" lambda_function.py)
MILJO=$(python3 -c "import json,sys; print(json.dumps({'Variables': {'AVSENDER': sys.argv[1], 'MOTTAKERE': sys.argv[2], 'OPPRINNELSER': sys.argv[3], 'KVITTERING': '0'}}))" "$AVSENDER" "$MOTTAKERE" "$OPPRINNELSER")
if a lambda get-function --function-name "$NAVN" >/dev/null 2>&1; then
  gjor a lambda update-function-code --function-name "$NAVN" --zip-file "fileb://$ZIP" >/dev/null
  [ -z "${TORR:-}" ] && a lambda wait function-updated --function-name "$NAVN"
  gjor a lambda update-function-configuration --function-name "$NAVN" --environment "$MILJO" >/dev/null
else
  gjor a lambda create-function --function-name "$NAVN" --runtime python3.12 --handler lambda_function.lambda_handler \
    --role "$ROLLE_ARN" --zip-file "fileb://$ZIP" --timeout 10 --memory-size 128 --architectures arm64 \
    --description "Gruppeforespørsler fra kverneriet.no til restaurantene (Holt Media)" --environment "$MILJO" >/dev/null
  [ -z "${TORR:-}" ] && a lambda wait function-active --function-name "$NAVN"
fi
gjor a lambda put-function-concurrency --function-name "$NAVN" --reserved-concurrent-executions 5 >/dev/null

CORS="{\"AllowOrigins\":[\"https://kverneriet.no\",\"https://www.kverneriet.no\"],\"AllowMethods\":[\"POST\"],\"AllowHeaders\":[\"content-type\"],\"MaxAge\":86400}"
if a lambda get-function-url-config --function-name "$NAVN" >/dev/null 2>&1; then
  gjor a lambda update-function-url-config --function-name "$NAVN" --auth-type NONE --cors "$CORS" >/dev/null
else
  gjor a lambda create-function-url-config --function-name "$NAVN" --auth-type NONE --cors "$CORS" >/dev/null
  gjor a lambda add-permission --function-name "$NAVN" --statement-id offentlig-url --action lambda:InvokeFunctionUrl \
    --principal '*' --function-url-auth-type NONE >/dev/null
  # Fra oktober 2025 krever en offentlig Function URL også lambda:InvokeFunction
  gjor a lambda add-permission --function-name "$NAVN" --statement-id offentlig-url-invoke --action lambda:InvokeFunction \
    --principal '*' --invoked-via-function-url >/dev/null || echo "  (InvokeFunction-tillatelsen ble ikke lagt til, se README)"
fi
URL=$(a lambda get-function-url-config --function-name "$NAVN" --query FunctionUrl --output text 2>/dev/null || echo "")
echo "  Function URL: $URL"

echo "== 4. content/skjema.json"
if [ -n "$URL" ] && [ -z "${TORR:-}" ]; then
  python3 -c "import json,sys; json.dump({'gruppeforesporsel': sys.argv[1]}, open(sys.argv[2], 'w'), indent=1)" "$URL" "$ROT/content/skjema.json"
  echo "  skrevet. Bygg og push nettsiden, så sender skjemaet hit."
fi
