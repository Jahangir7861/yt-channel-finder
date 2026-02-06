"""
Configuration module for YouTube Channel Finder
Contains all keywords, settings, and category mappings
"""

# Fiverr Category Keywords Mapping
CATEGORY_KEYWORDS = {
    "Graphics & Design": [
        "logo design tutorial",
        "branding design",
        "canva design tutorial",
        "photoshop design",
        "social media post design",
        "ui ux design tutorial",
        "graphic design for beginners",
        "adobe illustrator tutorial"
    ],
    "Digital Marketing": [
        "seo tutorial",
        "facebook ads tutorial",
        "google ads for beginners",
        "email marketing tools",
        "social media marketing strategy",
        "content marketing tutorial",
        "digital marketing course",
        "instagram marketing tutorial"
    ],
    "Writing & Translation": [
        "copywriting tutorial",
        "seo content writing",
        "blog writing tips",
        "ai writing tools",
        "technical writing tutorial",
        "content writing course",
        "how to write better"
    ],
    "Video & Animation": [
        "video editing tutorial",
        "after effects animation",
        "youtube video editing",
        "motion graphics tutorial",
        "explainer video tutorial",
        "premiere pro tutorial",
        "video editing for beginners"
    ],
    "Programming & Tech": [
        "website development tutorial",
        "wordpress development",
        "shopify store tutorial",
        "web app development",
        "python automation tutorial",
        "api integration tutorial",
        "web development course",
        "coding for beginners"
    ],
    "AI Services": [
        "ai tools for business",
        "chatgpt tutorial",
        "ai automation workflow",
        "prompt engineering",
        "ai content creation tools",
        "best ai tools",
        "ai for beginners"
    ],
    "Business & Consulting": [
        "business automation tools",
        "crm setup tutorial",
        "notion for business",
        "process automation",
        "startup tools tutorial",
        "productivity tools",
        "business software tutorial"
    ]
}

# Affiliate Intent Keywords
AFFILIATE_KEYWORDS = [
    "tutorial", "how to", "review", "best", "top",
    "vs", "comparison", "compare", "guide", "tools for",
    "tool", "software", "course", "learn", "training",
    "step by step", "walkthrough", "beginners", "getting started",
    "tips", "tricks", "hacks", "ultimate", "complete guide",
    "masterclass", "explained", "everything you need to know"
]

# Negative keywords (channels to avoid)
NEGATIVE_KEYWORDS = [
    "fiverr affiliate", "fiverr seller", "fiverr gig",
    "make money fiverr", "fiverr earnings", "fiverr income"
]

# Browser User Agents (rotate for stealth)
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
]
