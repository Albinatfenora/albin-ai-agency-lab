"""
Example usage of the Email Filtering System
"""

from email_filter import EmailFilter, Email


def main():
    """Demonstrate email filtering capabilities"""

    # Create email filter
    email_filter = EmailFilter()

    print("=" * 70)
    print("EMAIL FILTERING SYSTEM - DEMO")
    print("=" * 70)
    print()

    # Test cases
    test_emails = [
        Email(
            sender="boss@company.com",
            subject="URGENT: Critical bug in production",
            body="We have a critical issue that needs immediate attention. Please respond ASAP.",
            received_date="2025-11-13T10:30:00"
        ),
        Email(
            sender="spam@tempmail.com",
            subject="You won the lottery! Click here now!!!",
            body="Congratulations! You won $1,000,000. Click here to claim your prize NOW!",
            received_date="2025-11-13T09:15:00"
        ),
        Email(
            sender="newsletter@company.com",
            subject="Weekly Newsletter - November 2025",
            body="Here's your weekly digest of company news and updates. Unsubscribe anytime.",
            received_date="2025-11-13T08:00:00"
        ),
        Email(
            sender="colleague@company.com",
            subject="Meeting notes from yesterday",
            body="Here are the notes from yesterday's team meeting for your review.",
            received_date="2025-11-13T11:00:00"
        ),
        Email(
            sender="invalid-email",
            subject="Check this out",
            body="Click here for amazing deals: http://bit.ly/suspicious",
            received_date="2025-11-13T07:30:00",
            attachments=["document.exe"]
        ),
        Email(
            sender="security@bank.com",
            subject="Security Alert: Action Required",
            body="Your account needs immediate verification. Please confirm your identity ASAP.",
            received_date="2025-11-13T12:00:00"
        ),
    ]

    # Filter each email
    for i, email in enumerate(test_emails, 1):
        print(f"Email #{i}")
        print(f"From: {email.sender}")
        print(f"Subject: {email.subject}")
        print(f"Body: {email.body[:60]}...")

        result = email_filter.filter_email(email)

        print(f"\nFiltering Result:")
        print(f"  - Bad Email: {'YES' if result.is_bad else 'NO'}")
        print(f"  - Urgent: {'YES' if result.is_urgent else 'NO'}")
        print(f"  - Urgency Level: {result.urgency_level}")
        print(f"  - Spam Score: {result.spam_score:.2f}")
        print(f"  - Reasons: {', '.join(result.reasons)}")

        # Decision
        if result.is_bad:
            print(f"  ⚠️  DECISION: FILTER OUT (Bad Email)")
        elif not result.is_urgent:
            print(f"  ℹ️  DECISION: FILTER OUT (Not Urgent)")
        else:
            print(f"  ✓ DECISION: KEEP (Good and Urgent)")

        print("-" * 70)
        print()

    # Demonstrate batch filtering
    print("\n" + "=" * 70)
    print("BATCH FILTERING: Getting only good and urgent emails")
    print("=" * 70)
    print()

    good_urgent_emails = email_filter.get_good_urgent_emails(test_emails)

    print(f"Total emails: {len(test_emails)}")
    print(f"Good and urgent emails: {len(good_urgent_emails)}")
    print()

    for email in good_urgent_emails:
        print(f"✓ {email.subject}")
        print(f"  From: {email.sender}")
        print()


if __name__ == "__main__":
    main()
