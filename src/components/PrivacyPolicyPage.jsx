const PRIVACY_SECTIONS = [
  {
    number: "1",
    title: "Information We Collect",
    body: "We collect your full name, email address, Safaricom/M-Pesa phone number, party size, booking details, and messages sent through the Contact Us form.",
  },
  {
    number: "2",
    title: "How We Use Your Information",
    body: "We use your information to process trail and adventure bookings, send booking and payment confirmations, coordinate meetups and safety briefings, and respond to your inquiries.",
  },
  {
    number: "3",
    title: "M-Pesa & Payment Processing (Paystack)",
    body: "Payments are processed securely through Paystack and Safaricom M-Pesa. Kisumu Explorers never collects or stores your M-Pesa PIN or OTP only transaction references and masked phone numbers are kept for verification and support.",
  },
  {
    number: "4",
    title: "Community & Event Photography",
    body: "Group photos taken on hikes and adventure outings may be used in our website gallery or on our social media channels. Participants may opt out ahead of an outing or request photo removal at any time.",
  },
  {
    number: "5",
    title: "Who We Share Data With",
    body: "We share personal data only with essential service providers Paystack for payment processing, email delivery and hosting providers, and local trail guides or park operators when required for safety or entry. We never sell your personal data.",
  },
  {
    number: "6",
    title: "Cookies & Essential Storage",
    body: "We use essential cookies and browser storage only for core site preferences and staff sessions. If optional analytics are added in the future, this policy will be updated accordingly.",
  },
  {
    number: "7",
    title: "Data Security",
    body: "We protect your personal information using HTTPS encryption, restricted staff access, redacted logs, and secure database storage.",
  },
  {
    number: "8",
    title: "Data Retention",
    body: "Booking records, payment references, and contact inquiries are kept only for as long as needed for accounting, customer support, and legal compliance, after which they are deleted or anonymized.",
  },
  {
    number: "9",
    title: "Your Rights (Kenya Data Protection Act, 2019)",
    body: "Under the Kenya Data Protection Act, 2019, you have the right to access, correct, delete, or object to the processing of your personal data, and to withdraw your consent at any time.",
  },
  {
    number: "10",
    title: "Children & Minors",
    body: "Minors may attend Kisumu Explorers trips only with a parent or guardian's booking and consent.",
  },
  {
    number: "11",
    title: "Third-Party Links",
    body: "Social media links on this site (Instagram, TikTok, Facebook, Twitter) are governed by those platforms' own privacy policies.",
  },
  {
    number: "12",
    title: "Policy Updates & Contact Details",
    body: "Updates to this Privacy Policy will be posted on this page with an effective date. For any privacy questions or data requests, contact us at ",
    email: "info@kisumuexplorers.com",
  },
];

export default function PrivacyPolicyPage() {
  return (
    <div
      data-nav-bg="dark"
      className="min-h-screen bg-[#f5f1e8] text-[#262216] pt-32 sm:pt-36 md:pt-40 pb-20 sm:pb-28 px-6 sm:px-10 lg:px-12"
    >
      <article className="mx-auto max-w-2xl">
        <header className="mb-12 sm:mb-16 text-center">
          <h1 className="text-3xl sm:text-4xl lg:text-[40px] font-extrabold tracking-tight leading-[1.15] text-[#1f1b10] [text-wrap:balance]">
            Kisumu Explorers Privacy Policy
          </h1>
        </header>

        <div className="space-y-9 sm:space-y-10">
          {PRIVACY_SECTIONS.map((section) => (
            <section key={section.number} className="space-y-3">
              <h2 className="text-lg sm:text-xl font-bold tracking-tight text-[#1f1b10] tabular-nums">
                {section.number}. {section.title}
              </h2>
              <p className="text-[15px] sm:text-base leading-[1.7] text-[#3a3529]">
                {section.body}
                {section.email && (
                  <>
                    <a
                      href={`mailto:${section.email}`}
                      className="font-semibold text-[#332d1b] underline underline-offset-4 hover:text-[#e75606] transition-colors"
                    >
                      {section.email}
                    </a>
                    .
                  </>
                )}
              </p>
            </section>
          ))}
        </div>
      </article>
    </div>
  );
}
