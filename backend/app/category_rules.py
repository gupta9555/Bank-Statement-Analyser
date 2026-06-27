import re
from functools import lru_cache

CATEGORY_RULES: dict[str, list[str]] = {
    "Salary": [
        r"\bsalary\b", r"\bsal\b", r"\bpayroll\b", r"\bwages\b", r"\bcompensation\b",
        r"\bmonthly pay\b", r"\bemployer\b", r"\bhr\b", r"\bincentive\b", r"\bbonus\b",
        r"\breimbursement\b", r"\bstipend\b", r"\bpay slip\b", r"\bctc\b", r"\bnet pay\b",
    ],
    "Loan": [
        r"\bloan\b", r"\bpersonal loan\b", r"\bhome loan\b", r"\bcar loan\b", r"\bvehicle loan\b",
        r"\beducation loan\b", r"\bgold loan\b", r"\bloan disbursal\b", r"\bfinserv\b", r"\bcapital first\b",
        r"\btata capital\b", r"\bbajaj finance\b", r"\bfullerton\b", r"\bmahindra finance\b", r"\bclix\b",
    ],
    "EMI": [
        r"\bemi\b", r"\be\.m\.i\b", r"\bnach\b", r"\becs\b", r"\bmandate\b", r"\bauto debit\b",
        r"\bloan repay\b", r"\binstal?lment\b", r"\bconsumer durable\b", r"\bcredit card autopay\b",
        r"\bsi debit\b", r"\bstanding instruction\b", r"\bach debit\b", r"\brecurring debit\b",
    ],
    "Food": [
        r"\bgrocery\b", r"\bsupermarket\b", r"\bbigbasket\b", r"\blink basket\b", r"\bzepto\b",
        r"\bblinkit\b", r"\bdmart\b", r"\breliance fresh\b", r"\bmore retail\b", r"\bspencer\b",
        r"\bfood\b", r"\bmilk\b", r"\bvegetable\b", r"\bfruit\b", r"\bmeat\b", r"\bbakery\b",
        r"\bkirana\b", r"\bgrofer\b", r"\bnatures basket\b",
    ],
    "Dining": [
        r"\brestaurant\b", r"\bcafe\b", r"\bcoffee\b", r"\bswiggy\b", r"\bzomato\b", r"\bdominos\b",
        r"\bpizza hut\b", r"\bkfc\b", r"\bmcdonald\b", r"\bbarbeque\b", r"\bsubway\b",
        r"\bchaayos\b", r"\bstarbucks\b", r"\bburger\b", r"\bdining\b", r"\bfood delivery\b",
    ],
    "Shopping": [
        r"\bamazon\b", r"\bflipkart\b", r"\bmyntra\b", r"\bajio\b", r"\bnykaa\b", r"\bmeesho\b",
        r"\bshopping\b", r"\bretail\b", r"\bmall\b", r"\blifestyle\b", r"\bshoppers stop\b",
        r"\bcroma\b", r"\breliance digital\b", r"\bvijay sales\b", r"\btata cliq\b", r"\bsnapdeal\b",
        r"\bfirstcry\b", r"\bdecathlon\b", r"\bhm\b", r"\bzara\b", r"\bwestside\b",
    ],
    "Travel": [
        r"\buber\b", r"\bola\b", r"\brapido\b", r"\bmetro\b", r"\birctc\b", r"\brailway\b",
        r"\bflight\b", r"\bair india\b", r"\bindigo\b", r"\bspicejet\b", r"\bvistara\b",
        r"\bmakemytrip\b", r"\bgoibibo\b", r"\byatra\b", r"\bagoda\b", r"\bbooking\.com\b",
        r"\bhotel\b", r"\bpetrol\b", r"\bfuel\b", r"\btoll\b", r"\bfastag\b", r"\btravel\b",
    ],
    "Healthcare": [
        r"\bhospital\b", r"\bclinic\b", r"\bmedical\b", r"\bmedicine\b", r"\bpharmacy\b",
        r"\bapollo\b", r"\b1mg\b", r"\bpharmeasy\b", r"\bnetmeds\b", r"\blab\b", r"\bdiagnostic\b",
        r"\bdoctor\b", r"\bdental\b", r"\bhealth\b", r"\bpathology\b", r"\bpracto\b",
    ],
    "Investment": [
        r"\bmutual fund\b", r"\bsip\b", r"\binvest\b", r"\bzerodha\b", r"\bgroww\b", r"\bupstox\b",
        r"\bsmallcase\b", r"\bstock\b", r"\bshares\b", r"\bdemat\b", r"\bnse\b", r"\bbse\b",
        r"\bipo\b", r"\bnav\b", r"\basset management\b", r"\bamc\b", r"\bwealth\b", r"\bcoin\b",
    ],
    "Utilities": [
        r"\belectricity\b", r"\bwater bill\b", r"\bgas bill\b", r"\butility\b", r"\bbescom\b",
        r"\btneb\b", r"\bmseb\b", r"\badani electricity\b", r"\btorrent power\b", r"\bigl\b",
        r"\bmahanagar gas\b", r"\bmaintenance\b", r"\bsociety\b", r"\bbillpay\b",
    ],
    "Telecom": [
        r"\bairtel\b", r"\bjio\b", r"\bvodafone\b", r"\bvi\b", r"\bbsnl\b", r"\bmobile recharge\b",
        r"\bpostpaid\b", r"\bprepaid\b", r"\bbroadband\b", r"\bfiber\b", r"\binternet\b",
        r"\btelecom\b", r"\bdth\b", r"\btata sky\b", r"\bdish tv\b",
    ],
    "Entertainment": [
        r"\bnetflix\b", r"\bprime video\b", r"\bhotstar\b", r"\bdisney\b", r"\bspotify\b",
        r"\byoutube premium\b", r"\bbookmyshow\b", r"\bmovie\b", r"\bcinema\b", r"\bpvr\b",
        r"\binox\b", r"\bgaana\b", r"\bzee5\b", r"\bsonyliv\b", r"\bott\b", r"\bgaming\b",
    ],
    "Education": [
        r"\bschool\b", r"\bcollege\b", r"\buniversity\b", r"\btuition\b", r"\bfees\b",
        r"\beducation\b", r"\bcourse\b", r"\budemy\b", r"\bcoursera\b", r"\bedx\b",
        r"\bbyjus\b", r"\bunacademy\b", r"\bvedantu\b", r"\bexam\b", r"\bbook store\b",
    ],
    "Insurance": [
        r"\binsurance\b", r"\blic\b", r"\bpolicy\b", r"\bpremium\b", r"\bhdfc ergo\b",
        r"\bicici lombard\b", r"\bstar health\b", r"\bmax life\b", r"\bsbi life\b",
        r"\bterm plan\b", r"\bhealth cover\b", r"\bmotor insurance\b",
    ],
    "UPI": [
        r"\bupi\b", r"\bgoogle pay\b", r"\bgpay\b", r"\bphonepe\b", r"\bpaytm\b", r"\bbhim\b",
        r"\bcred\b", r"\bamazon pay\b", r"\brazorpay\b", r"\bcashfree\b", r"\bpayu\b",
        r"\bcollect request\b", r"\bqr\b", r"\bvpa\b",
    ],
    "Transfer": [
        r"\bneft\b", r"\brtgs\b", r"\bimps\b", r"\bfund transfer\b", r"\btransfer\b",
        r"\bonline transfer\b", r"\bself transfer\b", r"\binter bank\b", r"\bintra bank\b",
        r"\bbeneficiary\b", r"\bchq\b", r"\bcheque\b", r"\bdd\b", r"\bdemand draft\b",
    ],
    "Cash Withdrawal": [
        r"\batm\b", r"\bcash wdl\b", r"\bcash withdrawal\b", r"\bnwd\b", r"\beaw\b",
        r"\bwithdrawal\b", r"\bcash at pos\b", r"\bcash deposit machine\b", r"\bcdm\b",
    ],
    "Rent": [
        r"\brent\b", r"\bhouse rent\b", r"\bflat rent\b", r"\bowner\b", r"\blandlord\b",
        r"\btenant\b", r"\blease\b", r"\bpg rent\b", r"\bhostel rent\b",
    ],
}


@lru_cache
def compiled_rules() -> dict[str, list[re.Pattern[str]]]:
    return {
        category: [re.compile(pattern, re.IGNORECASE) for pattern in patterns]
        for category, patterns in CATEGORY_RULES.items()
    }


def categorize(description: str) -> str:
    for category, patterns in compiled_rules().items():
        if any(pattern.search(description) for pattern in patterns):
            return category
    return "Other"
