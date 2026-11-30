"""The handbook of scenes 3 and 4: 120 page titles of an imaginary company.

Written for the film (there is no such company). What is real is what the film
shows about them: every page and the question are embedded with a real sentence
model, and every score on screen is a cosine similarity between those vectors
(``generate_assets.py``). The topics are only used to check the map afterwards:
the model never sees them.
"""

from __future__ import annotations

HANDBOOK = {
    "Time off": [
        "Annual leave: how many vacation days you get",
        "Requesting vacation days in the calendar",
        "Sick leave and doctor's notes",
        "Parental leave for mothers and fathers",
        "Public holidays and office closure dates",
        "Unpaid leave and sabbaticals",
        "Bereavement leave after a death in the family",
        "Carrying unused vacation days over to next year",
        "Leave to care for a sick child",
        "Time off for moving house",
        "Study leave before an exam",
        "Returning to work after a long illness",
        "Leave for your wedding",
        "Half days off and compensatory rest",
        "Jury duty and other civic leave",
    ],
    "Travel": [
        "Booking flights for a business trip",
        "Hotel price limits by city",
        "Claiming taxi and train fares",
        "Meal allowance while travelling",
        "Renting a car abroad",
        "Travel insurance for business trips",
        "Visa applications for international travel",
        "Driving your own car: mileage rates",
        "Business class and seat upgrades",
        "Booking a train ticket",
        "Travelling to high-risk countries",
        "Extending a business trip for a personal holiday",
        "Airport transfers and parking at the airport",
        "Cancelling or changing a flight",
        "Vaccinations before travelling abroad",
    ],
    "Expenses": [
        "Submitting an expense report",
        "Receipts required for reimbursement",
        "Corporate credit card: limits and statements",
        "Client dinners and entertainment costs",
        "Paying a supplier invoice",
        "Opening a purchase order",
        "Spending limits and who approves them",
        "Cash advances before a long trip",
        "Lost receipts: what to do",
        "Reimbursement dates and bank transfers",
        "Value-added tax on purchases abroad",
        "Buying office supplies and small equipment",
        "Subscriptions and software purchases",
        "Currency conversion for foreign expenses",
        "Splitting a bill between two projects",
    ],
    "Computers": [
        "Troubleshooting a laptop that does not power on",
        "Resetting a forgotten password",
        "Connecting to the VPN from home",
        "Installing software from the self-service portal",
        "What to do when the printer is offline",
        "Requesting a new monitor, keyboard or headset",
        "Setting up email on a mobile phone",
        "Recovering a deleted file from the shared drive",
        "A slow computer: freeing up disk space",
        "Fixing echo and frozen screens in video calls",
        "Replacing a cracked laptop screen",
        "Operating system updates and restarts",
        "Getting access to a shared folder",
        "Ordering a laptop for a new colleague",
        "Guest Wi-Fi for visitors",
    ],
    "Security": [
        "Reporting a phishing email",
        "Two-factor authentication on your phone",
        "A lost or stolen device: who to call",
        "Handling the personal data of customers",
        "Encrypting confidential files",
        "Locking your screen and keeping a clean desk",
        "Password rules: length and reuse",
        "Reporting a data breach",
        "Sharing documents outside the company",
        "USB sticks and external hard drives",
        "Working on public Wi-Fi in cafes and airports",
        "Shredding confidential paper documents",
        "Classifying information: public, internal, secret",
        "Bring your own device to work",
        "Strangers following you through the entrance door",
    ],
    "Pay": [
        "Reading your payslip",
        "Salary payment dates",
        "The annual bonus and how it is calculated",
        "Pension plan contributions",
        "Health insurance for you and your family",
        "Stock options and vesting",
        "Meal vouchers",
        "Commuting allowance for public transport",
        "Salary reviews and raises",
        "Overtime pay",
        "Income tax forms at the end of the year",
        "Childcare subsidy",
        "Life and disability insurance",
        "Gym membership discount",
        "Employee discounts on company products",
    ],
    "Office": [
        "Pets and animals on company premises",
        "Booking a meeting room",
        "Parking spaces and electric car chargers",
        "Cafeteria opening hours and menus",
        "Fire drills and evacuation routes",
        "Bicycle storage and showers",
        "Recycling and waste sorting on each floor",
        "Heating and air conditioning problems",
        "Receiving personal parcels at reception",
        "Quiet rooms and phone booths",
        "First-aid kits and trained first-aiders",
        "Lost and found",
        "Kitchen rules: the fridge and the dishwasher",
        "Children and family members visiting the office",
        "Access badges for visitors",
    ],
    "Careers": [
        "Opening a new position",
        "Interview guidelines for hiring managers",
        "Referral bonus for recommending a candidate",
        "Onboarding checklist for new joiners",
        "The probation period",
        "The annual performance review",
        "Promotion criteria and timing",
        "Training budget and course approval",
        "The mentoring programme",
        "Applying for a job in another team",
        "Internships and student jobs",
        "Resignation and notice periods",
        "Exit interviews",
        "Job offer letters and contracts",
        "Career paths for engineers and managers",
    ],
}

# The question of scene 3, the page a keyword search would return for it, and the
# page whose neighbours scene 4 shows as "related pages".
QUESTION = "Can I bring my dog to work?"
KEYWORD_PAGE = "Bring your own device to work"
LIKED_PAGE = "Parental leave for mothers and fathers"
# The three pages scene 3 shows as cards before the whole handbook arrives.
SAMPLE_PAGES = (
    "Booking flights for a business trip",
    "Resetting a forgotten password",
    "Parental leave for mothers and fathers",
)


def pages():
    """Every page as ``(title, topic)``, in handbook order."""
    return [(title, topic) for topic, titles in HANDBOOK.items() for title in titles]
