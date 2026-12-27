set -u
B="https://www.stardoll.com/en"
list="/|kok /about/|about /clubs/|clubs /contest/|contest /design/|design /games/|games /help/|help /help/gdprPrivacyPolicy.php|gdpr-privacy /help/gdprTermsOfUse.php|gdpr-terms /parentConsent.php|parentConsent /party-chat/|party-chat /sitemap.php|sitemap-php /spotlight/|spotlight /spotlight/?postType=beauty|sp-beauty /spotlight/?postType=decor|sp-decor /spotlight/?postType=fashion|sp-fashion /spotlight/?postType=featured|sp-featured /starDesign.php|starDesign /starplaza.php|starplaza /stylingstudio/|stylingstudio /user/|user /user/friends.php|user-friends /dolls-games/|dolls-games /dolls-games/games.php|dg-games"
for e in $list; do
  p="${e%%|*}"; n="${e##*|}"
  curl -sSL -A "Mozilla/5.0 Chrome/131.0" --max-time 45 -o "pages/$n.html" -w "$n|%{http_code}|%{size_download}|%{url_effective}\n" "$B$p"
done
