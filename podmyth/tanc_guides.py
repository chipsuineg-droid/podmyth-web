"""Official TANC Confidence Hub cards, photographic banners, Size Guide charts, Pricing Guide, and Store Questions."""

_SG_PDF_BASE = "https://tanc.co.za/wp-content/uploads/"
_SG_IMG_BASE = "https://tanc.co.za/wp-content/uploads/2026/07/"

TANC_GUIDE_BANNERS = {
    "colour_hero": "https://tanc.co.za/wp-content/uploads/2026/06/Tanc_Banner_34.avif",
    "colour_cta": "https://tanc.co.za/wp-content/uploads/2026/06/Tanc_Banner_CTA_01.avif",
    "size_hero": "https://tanc.co.za/wp-content/uploads/2026/07/Tanc_Banner_117.avif",
    "size_cta": "https://tanc.co.za/wp-content/uploads/2026/06/Tanc_Banner_26.avif",
    "pricing_hero": "https://tanc.co.za/wp-content/uploads/2026/06/Tanc_Banner_28.avif",
    "pricing_embroidery": "https://tanc.co.za/wp-content/uploads/2026/06/Embroidery-Banner.avif",
    "pricing_cta": "https://tanc.co.za/wp-content/uploads/2026/06/Tanc_Banner_30.avif",
    "faq_hero": "https://tanc.co.za/wp-content/uploads/2026/06/Tanc_Banner_18.avif",
    "faq_common": "https://tanc.co.za/wp-content/uploads/2026/06/Tanc_Banner_33-scaled.avif",
    "faq_support_bg": "https://tanc.co.za/wp-content/uploads/2026/06/Tanc_Banner_31.avif",
    "faq_cta": "https://tanc.co.za/wp-content/uploads/2026/06/Tanc_Banner_24-2.avif",
}

TANC_CONFIDENCE_CARDS = [
    {
        "title": "Colour Guide",
        "image": "https://tanc.co.za/wp-content/uploads/2026/07/Colour-Guide_Image.avif",
        "url": "/podmerch/colour-guide",
        "alt": "TANC Colour Guide clinical shade chart",
    },
    {
        "title": "Size Guide",
        "image": "https://tanc.co.za/wp-content/uploads/2026/07/Size-Guide_Image.avif",
        "url": "/podmerch/size-guide",
        "alt": "TANC Size Guide measurement tape preview",
    },
    {
        "title": "Pricing Guide",
        "image": "https://tanc.co.za/wp-content/uploads/2026/07/Price-Guide_Image.avif",
        "url": "/podmerch/pricing-guide",
        "alt": "TANC Pricing Guide transparent rates preview",
    },
    {
        "title": "Frequently Asked Questions",
        "image": "https://tanc.co.za/wp-content/uploads/2026/07/FAQs_Image-1.avif",
        "url": "/podmerch/faqs",
        "alt": "Frequently Asked Questions preview",
    },
]

TANC_COMPARATIVE_SIZE_TABLE = {
    "headers": ["", "XXS", "XS", "S", "M", "L", "XL", "XXL", "3XL", "4XL"],
    "rows": [
        {
            "label": "Women's Sizing",
            "cells": ["26/28", "30/32", "33/34", "35/36", "38/39", "40/42", "43/44", "45/46", "47/48"],
        },
        {
            "label": "Men's Sizing",
            "cells": ["", "26/28", "30/31", "32/33", "34/35", "36/37", "38/39", "40/41", "42/44"],
        },
    ],
    "note": (
        "The table above is an indicative guide compared to standard numeric sizing. "
        "For example, if you are a female and you wear a size 33/34 pants, you will wear a size Small at TANC. "
        "If you are a male and you wear a size 32/33 pants, you will wear a size Medium at TANC."
    ),
}

TANC_SIZE_CHART_GROUPS = [
    {
        "id": "tanc-core-lite",
        "title": "TANC Core, TANC LITE and Clinical Outerwear",
        "count": 14,
        "items": [
            {"title": "TANC Core Top", "image": f"{_SG_IMG_BASE}Cerise_Scrubs_Women-Category_Thumbnail.avif", "pdf": f"{_SG_PDF_BASE}2026/07/00122-TANC-Core-Top-%E2%80%93-Unisex.pdf"},
            {"title": "TANC Core Bottoms", "image": f"{_SG_IMG_BASE}Navy-Blue_Lite-Scrubs_Women_02.avif", "pdf": f"{_SG_PDF_BASE}2026/07/04422-TANC-Core-Bottoms-%E2%80%93-Unisex.pdf"},
            {"title": "TANC LITE Top", "image": f"{_SG_IMG_BASE}Airforce-Blue-Grey_Lite-Scrubs_Women_03.avif", "pdf": f"{_SG_PDF_BASE}2026/07/001_22-TANC-Lite-Top-%E2%80%93-Unisex.pdf"},
            {"title": "TANC LITE Bottoms", "image": f"{_SG_IMG_BASE}Powder-Blue_Lite-Scrubs_Women_09.avif", "pdf": f"{_SG_PDF_BASE}2026/07/04422-TANC-Lite-Bottoms-Unisex.pdf"},
            {"title": "TANC Polycotton Printed Top", "image": f"{_SG_IMG_BASE}PT_Polycotton_Women_Jungle-Buccaneers_01.avif", "pdf": f"{_SG_PDF_BASE}2026/07/00122-TANC-Polycotton-Printed-Top-%E2%80%93-Unisex-1.pdf"},
            {"title": "TANC Cotton Spandex Printed Top", "image": f"{_SG_IMG_BASE}PT_Cotton-Spandex_Men_Hot-Air-Balloons_01.avif", "pdf": f"{_SG_PDF_BASE}2026/07/00122-TANC-Cotton-Spandex-Printed-Top-%E2%80%93-Unisex.pdf"},
            {"title": "Soft Shell Jacket (Women's)", "image": f"{_SG_IMG_BASE}Softshell_Black_Women_02.avif", "pdf": f"{_SG_PDF_BASE}2026/07/04122-Soft-shell-Jacket-%E2%80%93-Ladies.pdf"},
            {"title": "Soft Shell Jacket (Men's)", "image": f"{_SG_IMG_BASE}Soft-Shell_Men_Black_01.avif", "pdf": f"{_SG_PDF_BASE}2026/07/04022-Soft-shell-Jacket-%E2%80%93-Mens.pdf"},
            {"title": "Polar Fleece Jacket", "image": f"{_SG_IMG_BASE}Polar-Fleeces_Black_Men_02.avif", "pdf": f"{_SG_PDF_BASE}2026/07/06723-Polar-Fleece-Unisex.pdf"},
            {"title": "Clinical Lab Coat", "image": f"{_SG_IMG_BASE}LabCoats_Women-Category_Thumbnail.avif", "pdf": f"{_SG_PDF_BASE}2026/07/01522-Lab-Coat-%E2%80%93-Unisex.pdf"},
            {"title": "Long Sleeve Doctors Jacket", "image": f"{_SG_IMG_BASE}Dr-Jacket_Long-Sleeve_Men_01.avif", "pdf": f"{_SG_PDF_BASE}2026/08/LONG-SLEEVE-DRS-JACKET-UNISEX.pdf"},
            {"title": "Short Sleeve Doctors Jacket", "image": f"{_SG_IMG_BASE}Dr-Jacket_Short-Sleeve_Women_01.avif", "pdf": f"{_SG_PDF_BASE}2026/08/SHORT-SLEEVE-DRS-JACKET-UNISEX.pdf"},
            {"title": "Underscrub Slim Fit (Women's)", "image": f"{_SG_IMG_BASE}Coral_Tanc-Underscrubs_Women-Category_Thumbnail.avif", "pdf": f"{_SG_PDF_BASE}2026/07/16524-Underscrub-Slim-Fit-Ladies.pdf"},
            {"title": "Underscrub Slim Fit (Men's)", "image": f"{_SG_IMG_BASE}Under-Scrubs_Men-Category_Thumbnail.avif", "pdf": f"{_SG_PDF_BASE}2026/07/16424-Underscrub-Slim-Fit-Mens.pdf"},
        ],
    },
    {
        "id": "scrublab-women",
        "title": "ScrubLab Women's Sizing Guide",
        "count": 13,
        "items": [
            {"title": "Jasmine Modest Scrub Dress", "image": f"{_SG_IMG_BASE}Jasmine_Modest_Lavender_03.avif", "pdf": f"{_SG_PDF_BASE}2026/08/Jasmine-Modest-Scrub-Dress.pdf"},
            {"title": "Farrah Modest Straight Scrub Top", "image": f"{_SG_IMG_BASE}Farrah_Modest_Olive-Green_02.avif", "pdf": f"{_SG_PDF_BASE}2026/08/Farrah-Modest-Straight-Scrub-Top.pdf"},
            {"title": "Zara Modest Split Scrub Top", "image": f"{_SG_IMG_BASE}Zara_Modest_Slate_01.avif", "pdf": f"{_SG_PDF_BASE}2026/08/Zara-Modest-Split-Scrub-Top.pdf"},
            {"title": "Susie Maternity Scrub Top", "image": f"{_SG_IMG_BASE}Susie_Petrol_01.avif", "pdf": f"{_SG_PDF_BASE}2026/08/Susie-Maternity-Scrub-Top.pdf"},
            {"title": "Jess Scrub Golfer", "image": f"{_SG_IMG_BASE}Jess_Maroon_02.avif", "pdf": f"{_SG_PDF_BASE}2026/08/Jess-Scrub-Golfer-Ladies.pdf"},
            {"title": "Josie One Pocket Scrub Top", "image": f"{_SG_IMG_BASE}Josie_Black_03.avif", "pdf": f"{_SG_PDF_BASE}2026/08/Josie-1-Pocket-Scrub-Top.pdf"},
            {"title": "Lily Three Pocket Scrub Top", "image": f"{_SG_IMG_BASE}Lily_Coral_04.avif", "pdf": f"{_SG_PDF_BASE}2026/08/Lily-3-Pocket-Scrub-Top.pdf"},
            {"title": "Cleo Cargo Jogger Scrub Pants", "image": f"{_SG_IMG_BASE}Cleo_Raspberry_04.avif", "pdf": f"{_SG_PDF_BASE}2026/08/Cleo-Cargo-Jogger-Scrub-Pants.pdf"},
            {"title": "Lerato Maternity Scrub Pants", "image": f"{_SG_IMG_BASE}Lerato_Lavender_02.avif", "pdf": f"{_SG_PDF_BASE}2026/08/Lerato-Maternity-Scrub-Pants.pdf"},
            {"title": "Meg Straight Leg Cargo Scrub Pants", "image": f"{_SG_IMG_BASE}Meg_Black_04.avif", "pdf": f"{_SG_PDF_BASE}2026/08/Meg-Straight-Leg-Cargo-Scrub-Pants.pdf"},
            {"title": "Thoko Jogger Scrub Pants", "image": f"{_SG_IMG_BASE}Thoko_Navy_02.avif", "pdf": f"{_SG_PDF_BASE}2026/10/Thoko-Joggers-Scrub-Pants.pdf"},
            {"title": "Jen Straight Leg Scrub Pants", "image": f"{_SG_IMG_BASE}Jen_Petrol_05.avif", "pdf": f"{_SG_PDF_BASE}2026/10/Jen-Straight-Leg-Scrub-Pants.pdf"},
            {"title": "Wendy Polar Fleece Jacket", "image": f"{_SG_IMG_BASE}Navy_Polar-Fleece_Women_01.avif", "pdf": f"{_SG_PDF_BASE}2026/08/Wendy-Polar-Fleece-Ladies.pdf"},
        ],
    },
    {
        "id": "scrublab-men",
        "title": "ScrubLab Men's Sizing Guide",
        "count": 9,
        "items": [
            {"title": "Paul Scrub Golfer", "image": f"{_SG_IMG_BASE}Paul_Mauve_02.avif", "pdf": f"{_SG_PDF_BASE}2026/08/Paul-Scrub-Golfer-Mens.pdf"},
            {"title": "Jeff Double Pocket Scrub Top", "image": f"{_SG_IMG_BASE}Jeff_Powder-Blue_02.avif", "pdf": f"{_SG_PDF_BASE}2026/08/Jeff-Double-Pocket-Scrub-Top.pdf"},
            {"title": "Nick One Pocket Scrub Top", "image": f"{_SG_IMG_BASE}Nick_Olive-Green_02.avif", "pdf": f"{_SG_PDF_BASE}2026/08/Nick-1-Pocket-Scrub-Top.pdf"},
            {"title": "Leo Three Pocket Scrub Top", "image": f"{_SG_IMG_BASE}Leo_Petrol_03.avif", "pdf": f"{_SG_PDF_BASE}2026/08/Leo-3-Pocket-Scrub-Top.pdf"},
            {"title": "Craig Straight Leg Cargo Scrub Pants", "image": f"{_SG_IMG_BASE}Craig_Maroon_02.avif", "pdf": f"{_SG_PDF_BASE}2026/08/Craig-Straight-Leg-Cargo-Scrub-Pants.pdf"},
            {"title": "Thabo Straight Leg Scrub Pants", "image": f"{_SG_IMG_BASE}Thabo_Lavender_04.avif", "pdf": f"{_SG_PDF_BASE}2026/08/Thabo-Straight-Leg-Scrub-Pants.pdf"},
            {"title": "James Cargo Jogger Scrub Pants", "image": f"{_SG_IMG_BASE}James_Mint_02.avif", "pdf": f"{_SG_PDF_BASE}2026/08/James-Cargo-Jogger-Scrub-Pants.pdf"},
            {"title": "Ben Jogger Scrub Pants", "image": f"{_SG_IMG_BASE}Ben_Powder-Blue_02.avif", "pdf": f"{_SG_PDF_BASE}2026/08/Ben-Jogger-Scrub-Pants.pdf"},
            {"title": "Pablo Polar Fleece Jacket", "image": f"{_SG_IMG_BASE}Navy_Polar-Fleece_Men_01.avif", "pdf": f"{_SG_PDF_BASE}2026/08/Pablo-Polar-Fleece-Mens.pdf"},
        ],
    },
]

TANC_PRICING_GUIDE = {
    "tanc_range": [
        {
            "category": "Core Collection Scrubs",
            "headers": ["Item", "XXS", "XS", "S", "M", "L", "XL", "XXL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL"],
            "rows": [
                ["Sets", "$30.00", "$30.00", "$30.00", "$30.00", "$30.00", "$31.00", "$32.00", "$33.00", "$36.00", "$38.00", "$41.00", "$44.00", "$47.00"],
                ["Tops Only", "$18.00", "$18.00", "$18.00", "$18.00", "$18.00", "$19.00", "$20.00", "$21.00", "$23.00", "$26.00", "$29.00", "$32.00", "$35.00"],
                ["Pants Only", "$15.00", "$15.00", "$15.00", "$15.00", "$15.00", "$16.00", "$17.00", "$18.00", "$20.00", "$23.00", "$26.00", "$29.00", "$32.00"],
            ],
        },
        {
            "category": "LITE Collection Scrubs",
            "headers": ["Item", "XXS", "XS", "S", "M", "L", "XL", "XXL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL"],
            "rows": [
                ["Sets", "$35.00", "$35.00", "$35.00", "$35.00", "$35.00", "$36.00", "$37.00", "$38.00", "$41.00", "$43.00", "$46.00", "$49.00", "$52.00"],
                ["Tops Only", "$20.00", "$20.00", "$20.00", "$20.00", "$20.00", "$21.00", "$22.00", "$23.00", "$25.00", "$28.00", "$31.00", "$34.00", "$37.00"],
                ["Pants Only", "$18.00", "$18.00", "$18.00", "$18.00", "$18.00", "$19.00", "$20.00", "$21.00", "$23.00", "$26.00", "$29.00", "$32.00", "$35.00"],
            ],
        },
        {
            "category": "Printed Tops",
            "headers": ["Item", "XXS", "XS", "S", "M", "L", "XL", "XXL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL"],
            "rows": [
                ["Cotton Spandex Tops", "$20.00", "$20.00", "$20.00", "$20.00", "$20.00", "$20.00", "$21.00", "$22.00", "$23.00", "$24.00", "$25.00", "$26.00", "$27.00"],
                ["Polycotton Tops", "$20.00", "$20.00", "$20.00", "$20.00", "$20.00", "$20.00", "$21.00", "$22.00", "$23.00", "$24.00", "$25.00", "$26.00", "$27.00"],
            ],
        },
        {
            "category": "Jackets and Lab Coats",
            "headers": ["Item", "XXS", "XS", "S", "M", "L", "XL", "XXL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL"],
            "rows": [
                ["Doctors Jackets (Short Sleeve)", "$18.00", "$18.00", "$18.00", "$18.00", "$18.00", "$19.00", "$19.50", "$20.00", "$21.00", "$22.00", "$23.00", "$25.00", "$28.00"],
                ["Doctors Jackets (Long Sleeve)", "$18.00", "$18.00", "$18.00", "$18.00", "$18.00", "$19.00", "$19.50", "$20.00", "$21.00", "$22.00", "$23.00", "$25.00", "$28.00"],
                ["Lab Coats", "$20.00", "$20.00", "$20.00", "$20.00", "$20.00", "$21.00", "$21.50", "$22.00", "$23.00", "$24.00", "$25.00", "$27.00", "$30.00"],
            ],
        },
        {
            "category": "Gowns and Wraps",
            "headers": ["Item", "XXS", "XS", "S", "M", "L", "XL", "XXL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL"],
            "rows": [
                ["Nurses Wrap", "$28.00", "$28.00", "$28.00", "$28.00", "$28.00", "$29.00", "$30.00", "$31.00", "$34.00", "$36.00", "$39.00", "$42.00", "$45.00"],
                ["Surgical Grade Theatre Gowns", "$36.00", "$36.00", "$36.00", "$36.00", "$36.00", "$36.00", "$36.00", "$36.00", "$36.00", "$36.00", "-", "-", "-"],
                ["Polycotton Theatre Gowns", "$30.00", "$30.00", "$30.00", "$30.00", "$30.00", "$30.00", "$30.00", "$30.00", "$30.00", "-", "-", "-", "-"],
            ],
        },
        {
            "category": "Winter Wear",
            "headers": ["Item", "XXS", "XS", "S", "M", "L", "XL", "XXL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL"],
            "rows": [
                ["Triacetate Jacket", "$25.00", "$25.00", "$25.00", "$25.00", "$25.00", "$26.00", "$27.00", "$28.00", "$30.00", "$33.00", "$36.00", "$39.00", "$42.00"],
                ["Polar Fleece Jacket", "$25.00", "$25.00", "$25.00", "$25.00", "$25.00", "$26.00", "$27.00", "$28.00", "$30.00", "$33.00", "$36.00", "$39.00", "$42.00"],
                ["Soft Shell Jacket", "$36.00", "$36.00", "$36.00", "$36.00", "$36.00", "$37.00", "$38.00", "$40.00", "$43.00", "$46.00", "$49.00", "$52.00", "$55.00"],
            ],
        },
        {
            "category": "Water Resistant Scrubs",
            "headers": ["Item", "XXS", "XS", "S", "M", "L", "XL", "XXL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL"],
            "rows": [
                ["Water Resistant Scrubs", "$30.00", "$30.00", "$30.00", "$30.00", "$30.00", "$31.00", "$32.00", "$33.00", "$36.00", "$38.00", "$41.00", "$44.00", "$47.00"],
            ],
        },
        {
            "category": "Underscrub",
            "headers": ["Item", "XS", "S", "M", "L", "XL", "XXL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL"],
            "rows": [
                ["TANC Supersoft Underscrub", "$20.00", "$20.00", "$20.00", "$20.00", "$20.00", "$21.00", "$22.00", "$23.00", "$24.00", "$25.00", "$26.00", "$27.00"],
            ],
        },
        {
            "category": "Scrub Caps and Accessories",
            "headers": ["Item", "Price (USD)", "Sizing", "Notes"],
            "rows": [
                ["Theatre Scrub Caps", "$8.00", "One size fits all", "35 clinical shades"],
                ["Chef Style Scrub Caps", "$8.00", "One size fits all", "34 clinical shades"],
                ["Shower Style Scrub Caps", "$10.00", "One size fits all", "Relaxed volume"],
                ["TANC LITE Scrub Caps", "$8.00", "One size fits all", "15 LITE shades"],
                ["Theatre Booties", "$9.00", "One size fits all", "33 clinical shades"],
                ["Dentist Face Drapes", "$10.50", "Standard", "34 clinical shades"],
            ],
        },
    ],
    "scrublab_range": [
        {
            "category": "ScrubLab Women's and Men's Scrubs",
            "headers": ["Item", "XS", "S", "M", "L", "XL", "XXL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL"],
            "rows": [
                ["Tops", "$30.00", "$30.00", "$30.00", "$30.00", "$31.00", "$32.00", "$33.00", "$36.00", "$39.00", "$42.00", "$45.00", "$48.00"],
                ["Pants", "$30.00", "$30.00", "$30.00", "$30.00", "$31.00", "$32.00", "$33.00", "$36.00", "$39.00", "$42.00", "$45.00", "$48.00"],
            ],
        },
        {
            "category": "ScrubLab Women's and Men's Underscrubs",
            "headers": ["Item", "XS", "S", "M", "L", "XL", "XXL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL"],
            "rows": [
                ["Underscrub", "$25.00", "$25.00", "$25.00", "$25.00", "$25.00", "$26.00", "$27.00", "$28.00", "$29.00", "$30.00", "$31.00", "$32.00"],
            ],
        },
        {
            "category": "ScrubLab Women's and Men's Polar Fleece",
            "headers": ["Item", "XS", "S", "M", "L", "XL", "XXL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL"],
            "rows": [
                ["Polar Fleece", "$30.00", "$30.00", "$30.00", "$30.00", "$30.00", "$31.00", "$32.00", "$33.00", "$34.00", "$35.00", "$36.00", "$37.00"],
            ],
        },
        {
            "category": "ScrubLab Modest Range",
            "headers": ["Item", "XXS", "XS", "S", "M", "L", "XL", "XXL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL"],
            "rows": [
                ["Jasmine Scrub Dress", "$50.00", "$50.00", "$50.00", "$50.00", "$50.00", "$51.00", "$52.00", "$53.00", "$56.00", "$59.00", "$62.00", "$65.00", "$68.00"],
                ["Zara Split Shirt", "$40.00", "$40.00", "$40.00", "$40.00", "$40.00", "$41.00", "$42.00", "$43.00", "$46.00", "$49.00", "$52.00", "$55.00", "$58.00"],
                ["Farrah Straight Shirt", "$40.00", "$40.00", "$40.00", "$40.00", "$40.00", "$41.00", "$42.00", "$43.00", "$46.00", "$49.00", "$52.00", "$55.00", "$58.00"],
            ],
        },
        {
            "category": "ScrubLab Maternity Range",
            "headers": ["Item", "XXS", "XS", "S", "M", "L", "XL", "XXL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL"],
            "rows": [
                ["Susie Maternity Top", "$30.00", "$30.00", "$30.00", "$30.00", "$30.00", "$31.00", "$32.00", "$33.00", "$36.00", "$39.00", "$42.00", "$45.00", "$48.00"],
                ["Lerato Maternity Pants", "$35.00", "$35.00", "$35.00", "$35.00", "$35.00", "$36.00", "$37.00", "$38.00", "$41.00", "$44.00", "$47.00", "$50.00", "$53.00"],
            ],
        },
        {
            "category": "ScrubLab Scrub Caps",
            "headers": ["Item", "Price (USD)", "Sizing", "Notes"],
            "rows": [
                ["ScrubLab Scrub Caps", "$12.50", "One size fits all", "14 ScrubLab four-way stretch shades"],
            ],
        },
        {
            "category": "Embroidery, Stethoscopes and Zimbabwe Courier Delivery",
            "headers": ["Service or Item", "Price (USD)", "Details"],
            "rows": [
                ["Custom Name Embroidery (1 Line)", "+$3.00", "Upper chest pocket or scrub cap embroidery"],
                ["Additional Embroidery Line", "+$2.00", "Secondary department or clinical title line"],
                ["Hospital or Institutional Crest", "$6.00", "Coordinated badge stitching for clinic orders"],
                ["TANC Classic Stainless Steel Stethoscope", "$80.00", "Black and Navy Blue acoustic tubing"],
                ["3M Littmann Range", "$100.00 to $320.00", "Lightweight II, Classic III, Paediatric, Cardiology IV, Master Cardiology"],
                ["Harare and Nationwide Courier Delivery", "Calculated at checkout", "Same-day Harare courier or national dispatch across Zimbabwe"],
            ],
        },
    ],
}

TANC_FAQS = [
    {
        "group": "Common Questions We Hear",
        "items": [
            {
                "q": "What colours are available?",
                "a": "We supply 36 shades in TANC Core, 15 shades in TANC LITE, 14 shades in ScrubLab four-way stretch, and 14 limited-edition printed scrub tops. Open the Colour Guide to preview every shade and filter matching garments immediately.",
            },
            {
                "q": "How do I order mixed top and pants sizes?",
                "a": "Select Quick View on any Scrub Set and choose your Top Size and Pants Size separately before adding the garment to your Shopping Bag. Sets automatically reduce the cost compared to buying tops and pants separately.",
            },
            {
                "q": "I am having difficulty adding items to my shopping bag. What should I check?",
                "a": "Ensure that both a colour swatch and a size option are selected inside the configurator drawer. If an item is custom made to order, our team confirms preparation timelines right after checkout.",
            },
            {
                "q": "How do I pay for my orders?",
                "a": "Proceed to Checkout from your Shopping Bag and select EcoCash merchant checkout, USD bank transfer, or arrange direct payment with our Harare WhatsApp concierge before dispatch.",
            },
            {
                "q": "Can I amend or cancel my order?",
                "a": "Please contact our support team on WhatsApp (+263 784 881 010) or by electronic mail at info@podmyth.co.zw within 24 hours of placing your order. Once custom embroidery has started or the parcel has been dispatched, amendments cannot be completed.",
            },
            {
                "q": "How will I know if my order is confirmed?",
                "a": "You receive an order reference receipt immediately after completing checkout, which you can verify at any time on Check Order Status.",
            },
        ],
    },
    {
        "group": "Sizing, Shipping and Exchanges",
        "items": [
            {
                "q": "When will my order be processed and what is the delivery timeframe?",
                "a": "In-stock Harare orders are processed within 1 to 2 working days (please allow 2 to 5 working days if custom embroidery or made-to-order prints are included). Nationwide courier delivery across Zimbabwe typically arrives within 2 to 4 working days from dispatch.",
            },
            {
                "q": "How do I choose between TANC Core, TANC LITE, and ScrubLab?",
                "a": "TANC Core uses hard-wearing polycotton twill across 36 clinical shades for daily ward shifts. TANC LITE offers a softer, lighter 50 percent cotton and 50 percent polyester blend across 15 shades. ScrubLab uses four-way stretch fabric with an athletic fit.",
            },
            {
                "q": "How can I track my delivery?",
                "a": "Select Order Status in the Store footer or navigation bar and enter your PodMyth order code to view confirmation, packing, and courier dispatch updates.",
            },
            {
                "q": "I purchased the wrong size or colour. Can I exchange my garment?",
                "a": "Yes. We gladly exchange garments for a different size or colour provided the items have not been embroidered, altered, washed, or worn and are returned in original condition.",
            },
            {
                "q": "Can hospitals, medical schools, or clinical societies place group orders?",
                "a": "Yes. Message our WhatsApp concierge or contact info@podmyth.co.zw with your team sizing roster, colour selection, and badge artwork for coordinated group fulfilment.",
            },
            {
                "q": "I have received an incorrect or missing item. Whom should I contact?",
                "a": "Please contact our Customer Care team at info@podmyth.co.zw or WhatsApp +263 784 881 010 with your order number and we will dispatch any missing garment promptly.",
            },
        ],
    },
]
