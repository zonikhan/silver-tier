#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LinkedIn Auto-Poster - Automatically posts to LinkedIn for sales generation.

This script:
1. Reads business updates from /Plans/Business_Updates.md
2. Creates LinkedIn posts for sales generation
3. Posts via Playwright MCP or creates approval request
4. Logs all posts to /Logs/linkedin_posts.log

Usage:
    python auto_post_linkedin.py <vault_path> [--post]

Example:
    python auto_post_linkedin.py AI_Employee_Vault --post
"""

import sys
import json
from pathlib import Path
from datetime import datetime
from typing import Optional

try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False

# Post templates for sales generation
SALES_TEMPLATES = [
    {
        'type': 'product_launch',
        'content': """🚀 Exciting News!

We're launching {product_name} to help businesses like yours {benefit}.

Key benefits:
✅ {benefit_1}
✅ {benefit_2}
✅ {benefit_3}

Interested in learning more? DM me or visit {website}

#AI #Automation #Business #Innovation"""
    },
    {
        'type': 'thought_leadership',
        'content': """💡 Industry Insight

{insight}

What's your experience with this? Share in the comments!

#Leadership #Business #Growth"""
    },
    {
        'type': 'case_study',
        'content': """📈 Success Story

We helped {client} achieve {result} in {timeframe}.

How we did it:
1. {step_1}
2. {step_2}
3. {step_3}

Want similar results? Let's talk!

#Success #Results #Business"""
    },
    {
        'type': 'promotion',
        'content': """🎯 Special Offer

For a limited time, get {offer} on {service}.

Offer expires: {expiry}

Claim now: {cta_link}

#Offer #Deal #Business"""
    }
]


class LinkedInAutoPoster:
    def __init__(self, vault_path: Path):
        self.vault_path = vault_path
        self.plans = vault_path / 'Plans'
        self.pending_approval = vault_path / 'Pending_Approval'
        self.approved = vault_path / 'Approved'
        self.logs = vault_path / 'Logs'
        self.done = vault_path / 'Done'
        
        # Ensure folders exist
        for folder in [self.plans, self.pending_approval, self.approved, self.logs, self.done]:
            folder.mkdir(parents=True, exist_ok=True)
        
        self.playwright = None
        self.browser = None
        self.page = None

    def create_business_update_file(self):
        """Create a template for business updates."""
        update_file = self.plans / 'Business_Updates.md'
        if not update_file.exists():
            content = """---
type: business_updates
created: """ + datetime.now().isoformat() + """
status: active
---

# 📈 Business Updates for LinkedIn

Add your business updates below:

## Product Launches
- Product Name: 
- Benefit 1: 
- Benefit 2: 
- Benefit 3: 
- Website: 

## Success Stories
- Client: 
- Result: 
- Timeframe: 
- Steps: 

## Special Offers
- Offer: 
- Service: 
- Expiry: 
- CTA Link: 

## Industry Insights
- Insight: 

---
*Auto-poster will generate LinkedIn posts from these updates*
"""
            update_file.write_text(content, encoding='utf-8')
            print(f'✅ Created business updates template: {update_file}')
        return update_file

    def generate_posts_from_updates(self) -> list:
        """Generate LinkedIn posts from business updates."""
        posts = []
        update_file = self.plans / 'Business_Updates.md'
        
        if not update_file.exists():
            self.create_business_update_file()
            return posts
        
        content = update_file.read_text(encoding='utf-8')
        
        # Simple parsing - in production, use better parsing
        if 'Product Name:' in content:
            posts.append(self._fill_template('product_launch', content))
        if 'Client:' in content and 'Result:' in content:
            posts.append(self._fill_template('case_study', content))
        if 'Offer:' in content and 'Service:' in content:
            posts.append(self._fill_template('promotion', content))
        if 'Insight:' in content:
            posts.append(self._fill_template('thought_leadership', content))
        
        return posts

    def _fill_template(self, template_type: str, content: str) -> dict:
        """Fill a template with data from content."""
        template = next((t for t in SALES_TEMPLATES if t['type'] == template_type), None)
        if not template:
            return {'type': template_type, 'content': 'Template not found'}
        
        # Extract values from content (simple extraction)
        data = {}
        for line in content.split('\n'):
            if ':' in line and '-' not in line.split(':')[0]:
                key, value = line.split(':', 1)
                key = key.strip().lower().replace(' ', '_')
                value = value.strip()
                if value:  # Only add non-empty values
                    data[key] = value
        
        # Fill template
        post_content = template['content']
        for key, value in data.items():
            post_content = post_content.replace('{' + key + '}', value)
        
        # Handle product_launch specifically
        if template_type == 'product_launch':
            post_content = post_content.replace('{product_name}', data.get('product_name', 'AI Employee'))
            post_content = post_content.replace('{benefit}', data.get('benefit_1', 'automate your business'))
            post_content = post_content.replace('{benefit_1}', data.get('benefit_1', '24/7 monitoring'))
            post_content = post_content.replace('{benefit_2}', data.get('benefit_2', 'Auto responses'))
            post_content = post_content.replace('{benefit_3}', data.get('benefit_3', 'Sales automation'))
            post_content = post_content.replace('{website}', data.get('website', 'our website'))
        
        return {
            'type': template_type,
            'content': post_content,
            'generated': datetime.now().isoformat()
        }

    def create_approval_request(self, post: dict) -> Path:
        """Create approval request for a LinkedIn post."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        content = f'''---
type: approval_request
action_type: post_linkedin
post_type: {post.get('type', 'unknown')}
status: pending
created: {datetime.now().isoformat()}
---

# 💼 LinkedIn Post Approval Request

## Post Details
- **Type**: {post.get('type', 'unknown')}
- **Generated**: {post.get('generated', 'N/A')}

## Post Content

```text
{post.get('content', '')}
```

## To Approve
Move this file to `/Approved` folder.

## To Reject
Move this file to `/Rejected` folder.

---
*Created by LinkedIn Auto-Poster v0.2 (Silver Tier)*
'''
        filename = f'LINKEDIN_POST_{post.get("type", "unknown")}_{timestamp}.md'
        filepath = self.pending_approval / filename
        filepath.write_text(content, encoding='utf-8')
        print(f'  ✓ Created approval request: {filename}')
        return filepath

    def post_to_linkedin(self, post_content: str) -> bool:
        """Post content to LinkedIn using Playwright."""
        if not PLAYWRIGHT_AVAILABLE:
            print('❌ Playwright not available')
            return False
        
        try:
            print('🚀 Starting Playwright...')
            self.playwright = sync_playwright().start()
            self.browser = self.playwright.chromium.launch(
                headless=False,
                args=['--no-sandbox', '--disable-setuid-sandbox']
            )
            context = self.browser.new_context(
                viewport={'width': 1280, 'height': 720},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            self.page = context.new_page()
            
            # Navigate to LinkedIn
            print('📱 Navigating to LinkedIn...')
            self.page.goto('https://www.linkedin.com', wait_until='networkidle')
            
            # Wait for user to be logged in (manual first time)
            print('⏳ Please ensure you are logged in to LinkedIn...')
            self.page.wait_for_selector('[data-testid="chat-list"], [data-testid="update-components-text-box"]', timeout=60000)
            
            # Click on "Start a post"
            print('✍️  Clicking "Start a post"...')
            try:
                self.page.click('[data-testid="update-components-text-box"]')
            except:
                self.page.click('text=Start a post')
            
            # Wait for post dialog
            self.page.wait_for_selector('div[contenteditable="true"]', timeout=10000)
            
            # Type the post content
            print('📝 Writing post content...')
            editable = self.page.query_selector('div[contenteditable="true"]')
            if editable:
                editable.fill(post_content[:3000])  # LinkedIn character limit
            
            # Click Post button
            print('🚀 Posting...')
            try:
                self.page.click('button:has-text("Post")')
            except:
                self.page.click('[aria-label="Post"]')
            
            # Wait for success
            self.page.wait_for_selector('text=Your post has been shared', timeout=10000)
            
            print('✅ Post published successfully!')
            return True
            
        except Exception as e:
            print(f'❌ Error posting to LinkedIn: {e}')
            return False
        finally:
            if self.browser:
                self.browser.close()
            if self.playwright:
                self.playwright.stop()

    def log_post(self, post: dict, success: bool):
        """Log the post attempt."""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_file = self.logs / 'linkedin_posts.log'
        log_entry = f'{timestamp} | {post.get("type", "unknown")} | {"SUCCESS" if success else "FAILED"}\n'
        
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(log_entry)
        
        # Also create detailed log file
        detail_file = self.logs / f'linkedin_post_{datetime.now().strftime("%Y%m%d_%H%M%S")}.md'
        content = f'''---
type: linkedin_post_log
post_type: {post.get("type", "unknown")}
timestamp: {datetime.now().isoformat()}
status: {"posted" if success else "failed"}
---

# 💼 LinkedIn Post Log

## Details
- **Type**: {post.get("type", "unknown")}
- **Posted**: {datetime.now().isoformat()}
- **Status**: {"✅ Success" if success else "❌ Failed"}

## Content

```text
{post.get("content", "")}
```

---
*Logged by LinkedIn Auto-Poster v0.2*
'''
        detail_file.write_text(content, encoding='utf-8')

    def run(self, auto_post: bool = False):
        """Run the auto-poster."""
        print('🚀 LinkedIn Auto-Poster (Silver Tier)')
        print('=' * 50)
        
        # Generate posts from business updates
        print('\n📝 Generating posts from business updates...')
        posts = self.generate_posts_from_updates()
        
        if not posts:
            print('ℹ️  No posts generated. Create business updates in Plans/Business_Updates.md')
            self.create_business_update_file()
            return
        
        print(f'✅ Generated {len(posts)} post(s)')
        
        # Create approval requests
        print('\n📋 Creating approval requests...')
        for post in posts:
            self.create_approval_request(post)
        
        # If auto_post flag is set, process approved posts
        if auto_post:
            print('\n🚀 Processing approved posts...')
            approved_posts = list(self.approved.glob('LINKEDIN_POST_*.md'))
            
            for post_file in approved_posts:
                content = post_file.read_text(encoding='utf-8')
                # Extract post content from markdown
                if '```text' in content:
                    post_content = content.split('```text')[1].split('```')[0].strip()
                    
                    print(f'\n📱 Posting: {post_file.name}')
                    success = self.post_to_linkedin(post_content)
                    self.log_post({'type': 'approved', 'content': post_content}, success)
                    
                    if success:
                        # Move to Done
                        post_file.rename(self.done / post_file.name)
                        print(f'  ✓ Moved to Done')
                    else:
                        print(f'  ✗ Post failed - keeping in Approved')
        
        print('\n' + '=' * 50)
        print('✅ Auto-poster complete!')
        print('\nNext steps:')
        print('1. Review approval requests in Pending_Approval/')
        print('2. Move approved posts to Approved/')
        print('3. Run with --post flag to actually post: python auto_post_linkedin.py AI_Employee_Vault --post')


def main():
    if len(sys.argv) < 2:
        print('Usage: python auto_post_linkedin.py <vault_path> [--post]')
        print('  --post: Actually post to LinkedIn (requires browser login)')
        sys.exit(1)
    
    vault_path = Path(sys.argv[1])
    auto_post = '--post' in sys.argv
    
    if not vault_path.exists():
        print(f'❌ Vault path does not exist: {vault_path}')
        sys.exit(1)
    
    poster = LinkedInAutoPoster(vault_path)
    poster.run(auto_post=auto_post)


if __name__ == '__main__':
    main()
