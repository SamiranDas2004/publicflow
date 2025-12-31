import re

def clean_post_formatting(content: str) -> str:
    """
    Enforce LinkedIn post rules:
    - No asterisks (*) anywhere
    - Hashtags (#) allowed ONLY in final hashtag section
    - No markdown formatting
    """

    # Normalize line endings
    content = content.replace('\r\n', '\n').strip()

    lines = content.split('\n')

    body_lines = []
    hashtag_lines = []

    for line in lines:
        stripped = line.strip()

        # Line is a hashtag line ONLY if it starts with #
        if stripped.startswith('#'):
            hashtag_lines.append(stripped)
        else:
            body_lines.append(line)

    # Join body and clean forbidden characters
    body = '\n'.join(body_lines)

    # Remove ALL asterisks
    body = body.replace('*', '')

    # Remove ANY hashtags accidentally in body text
    body = re.sub(r'#\w+', '', body)

    # Clean markdown remnants
    body = re.sub(r'_{1,3}', '', body)
    body = re.sub(r'`+', '', body)

    # Remove numbered lists (1. 2. etc.)
    body = re.sub(r'^\s*\d+\.\s+', '', body, flags=re.MULTILINE)

    # Remove bullet points (-, •)
    body = re.sub(r'^\s*[-•]\s+', '', body, flags=re.MULTILINE)

    # Collapse extra newlines
    body = re.sub(r'\n{3,}', '\n\n', body).strip()

    # Clean hashtags section (NO asterisks allowed here either)
    hashtags = '\n'.join(hashtag_lines)
    hashtags = hashtags.replace('*', '')

    # Final output
    if hashtags:
        return f"{body}\n\n{hashtags}".strip()

    return body


content = "🌟 **Balancing Work Pressure and Personal Life Beyond the 9–5** 🌟\n\nIn today's fast-paced world, the lines between work and personal life can often blur, leaving many of us feeling overwhelmed and stretched thin. But achieving that elusive work-life balance is not just a dream—it's essential for our well-being and productivity. Here’s how you can start making that balance a reality!\n\n🔑 **1. Set Clear Boundaries:**  \nEstablish specific work hours and stick to them. Communicate these boundaries with your colleagues and supervisors. When your workday ends, resist the urge to check emails or finish tasks. Your personal time is sacred!\n\n🧘 **2. Prioritize Self-Care:**  \nRemember, you can’t pour from an empty cup. Engage in activities that rejuvenate you—whether it’s exercise, reading, or spending time with loved ones. A healthy mind and body lead to better focus and performance at work.\n\n📅 **3. Plan and Organize:**  \nUtilize tools and apps to manage your tasks efficiently. A well-organized day minimizes stress and allows you to allocate time for personal commitments. Don’t forget to schedule ‘me-time’ into your calendar!\n\n🤝 **4. Foster Flexible Work Arrangements:**  \nIf possible, advocate for flexible work options like remote work or adjusted hours. Flexibility can alleviate pressure and allow you to tailor your work schedule around personal needs.\n\n👥 **5. Connect with Others:**  \nDon’t go through it alone! Share your experiences with colleagues or join support groups that focus on work-life balance. Sometimes, just knowing others face similar challenges can be comforting and motivating.\n\n🌱 **6. Learn to Say No:**  \nTake a moment to evaluate your workload and your priorities. It’s okay to decline additional responsibilities that could overwhelm you. Focus on quality over quantity!\n\n📖 **7. Seek Professional Guidance:**  \nIf work pressure feels unmanageable, consider speaking to a mentor or a career coach. They can provide valuable insights and strategies tailored to your situation.\n\nIn conclusion, achieving work-life balance is an ongoing journey, not a destination. By implementing these strategies, you can create a more fulfilling and harmonious life both at work and beyond the 9–5.\n\n👉 What strategies do you use to maintain your balance? Share your experiences in the comments below!\n\n#WorkLifeBalance #SelfCare #Productivity #MentalHealth #CareerDevelopment #WorkplaceWellness #Leadership #ProfessionalGrowth #LifeBeyondWork #TimeManagement #Flexibility"
print(clean_post_formatting(content))