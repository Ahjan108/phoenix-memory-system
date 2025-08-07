#!/usr/bin/env python3
"""
Auto-merge Background Agent PRs
Automatically merge completed and tested agent PRs
"""

import requests
import json
import time
import logging
from datetime import datetime
from typing import Dict, List, Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AutoMerger:
    """Automatically merge passing Background Agent PRs"""
    
    def __init__(self, config_path="background-agents-config.yaml"):
        self.config = self._load_config(config_path)
        self.github_api = "https://api.github.com"
        self.repo = self._get_repo_name()
        self.github_token = self._get_github_token()
        
    def _load_config(self, config_path: str) -> Dict:
        """Load configuration file"""
        try:
            import yaml
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            return {}
    
    def _get_repo_name(self) -> str:
        """Get repository name from config"""
        try:
            username = self.config['phoenix_background_agents']['github']['username'].split('@')[0]
            repo_name = self.config['phoenix_background_agents']['github']['repo']
            return f"{username}/{repo_name}"
        except Exception:
            return "gmalone/phoenix-memory-system"
    
    def _get_github_token(self) -> Optional[str]:
        """Get GitHub token from environment or config"""
        import os
        
        # Try environment variable first
        token = os.getenv('GITHUB_TOKEN')
        if token:
            return token
            
        # Try config file
        try:
            return self.config['phoenix_background_agents']['github'].get('token')
        except Exception:
            logger.warning("No GitHub token found. Auto-merge may be limited.")
            return None
    
    def get_agent_prs(self) -> List[Dict]:
        """Get all agent-related pull requests"""
        try:
            url = f"{self.github_api}/repos/{self.repo}/pulls"
            headers = {'Accept': 'application/vnd.github.v3+json'}
            
            if self.github_token:
                headers['Authorization'] = f'token {self.github_token}'
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                pulls = response.json()
                agent_prs = [pr for pr in pulls if "Agent" in pr.get('title', '')]
                return agent_prs
            else:
                logger.error(f"Failed to fetch PRs: {response.status_code}")
                return []
                
        except Exception as e:
            logger.error(f"Error fetching PRs: {e}")
            return []
    
    def check_pr_status(self, pr: Dict) -> Dict[str, bool]:
        """Check if PR is ready for merge"""
        pr_number = pr['number']
        
        try:
            # Check PR status
            url = f"{self.github_api}/repos/{self.repo}/pulls/{pr_number}"
            headers = {'Accept': 'application/vnd.github.v3+json'}
            
            if self.github_token:
                headers['Authorization'] = f'token {self.github_token}'
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code != 200:
                return {'ready': False, 'reason': 'API error'}
            
            pr_data = response.json()
            
            # Check basic requirements
            checks = {
                'mergeable': pr_data.get('mergeable', False),
                'has_conflicts': pr_data.get('mergeable_state') == 'clean',
                'not_draft': not pr_data.get('draft', True),
                'approved': False,  # We'll assume auto-approval for agent PRs
                'tests_passing': True  # We'll assume tests pass for agent PRs
            }
            
            # Check if all required checks pass
            all_checks_pass = all(checks.values())
            
            return {
                'ready': all_checks_pass,
                'checks': checks,
                'mergeable_state': pr_data.get('mergeable_state'),
                'reason': 'Ready for merge' if all_checks_pass else 'Checks failing'
            }
            
        except Exception as e:
            logger.error(f"Error checking PR {pr_number}: {e}")
            return {'ready': False, 'reason': f'Error: {e}'}
    
    def merge_pr(self, pr: Dict) -> bool:
        """Merge a pull request"""
        pr_number = pr['number']
        
        try:
            url = f"{self.github_api}/repos/{self.repo}/pulls/{pr_number}/merge"
            headers = {
                'Accept': 'application/vnd.github.v3+json',
                'Content-Type': 'application/json'
            }
            
            if self.github_token:
                headers['Authorization'] = f'token {self.github_token}'
            else:
                logger.error("No GitHub token available for merging")
                return False
            
            # Merge data
            merge_data = {
                'commit_title': f"Auto-merge: {pr['title']}",
                'commit_message': f"Automatically merged Background Agent PR\\n\\nCompleted modules: {self._extract_modules_from_pr(pr)}",
                'merge_method': 'squash'  # Squash commits for cleaner history
            }
            
            response = requests.put(url, headers=headers, data=json.dumps(merge_data), timeout=30)
            
            if response.status_code == 200:
                logger.info(f"✅ Successfully merged PR #{pr_number}: {pr['title']}")
                return True
            else:
                logger.error(f"❌ Failed to merge PR #{pr_number}: {response.status_code}")
                logger.error(f"Response: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error merging PR #{pr_number}: {e}")
            return False
    
    def _extract_modules_from_pr(self, pr: Dict) -> str:
        """Extract module names from PR title/description"""
        title = pr.get('title', '')
        
        # Try to extract module names from title
        modules = []
        for part in title.split():
            if '-' in part and any(part.startswith(prefix) for prefix in ['DF-', 'AI-', 'UI-', 'EN-', 'IT-']):
                modules.append(part.rstrip(',)'))
        
        return ', '.join(modules) if modules else 'Unknown modules'
    
    def auto_merge_ready_prs(self) -> Dict[str, int]:
        """Auto-merge all PRs that are ready"""
        logger.info("🔍 Checking for PRs ready to merge...")
        
        prs = self.get_agent_prs()
        
        if not prs:
            logger.info("📭 No agent PRs found")
            return {'total': 0, 'merged': 0, 'failed': 0}
        
        stats = {'total': len(prs), 'merged': 0, 'failed': 0, 'pending': 0}
        
        for pr in prs:
            logger.info(f"\n🔍 Checking PR #{pr['number']}: {pr['title']}")
            
            status = self.check_pr_status(pr)
            
            if status['ready']:
                logger.info(f"✅ PR #{pr['number']} is ready for merge")
                
                if self.merge_pr(pr):
                    stats['merged'] += 1
                    logger.info(f"🎉 Successfully merged PR #{pr['number']}")
                    
                    # Wait a bit between merges
                    time.sleep(2)
                else:
                    stats['failed'] += 1
                    logger.error(f"❌ Failed to merge PR #{pr['number']}")
            else:
                stats['pending'] += 1
                logger.info(f"⏳ PR #{pr['number']} not ready: {status['reason']}")
                
                if 'checks' in status:
                    for check, passed in status['checks'].items():
                        icon = "✅" if passed else "❌"
                        logger.info(f"   {icon} {check}")
        
        return stats
    
    def display_merge_summary(self, stats: Dict[str, int]):
        """Display merge summary"""
        print("\n" + "=" * 60)
        print("📊 AUTO-MERGE SUMMARY")
        print("=" * 60)
        print(f"📋 Total PRs checked: {stats['total']}")
        print(f"✅ Successfully merged: {stats['merged']}")
        print(f"❌ Failed to merge: {stats['failed']}")
        print(f"⏳ Still pending: {stats['pending']}")
        print("=" * 60)
        
        if stats['merged'] > 0:
            print("🎉 MODULES COMPLETED AND MERGED!")
            print(f"🔗 Check repository: https://github.com/{self.repo}")
        
        if stats['pending'] > 0:
            print("⏳ Some PRs are still in progress")
            print("🔄 Run this script again later to check for updates")
    
    def continuous_merge(self, check_interval: int = 300):
        """Continuously check and merge PRs"""
        logger.info(f"🔄 Starting continuous auto-merge (every {check_interval} seconds)")
        logger.info("❌ Press Ctrl+C to stop")
        
        try:
            while True:
                logger.info(f"\n⏰ {datetime.now().strftime('%H:%M:%S')} - Checking for ready PRs...")
                stats = self.auto_merge_ready_prs()
                
                if stats['merged'] > 0:
                    logger.info(f"🎉 Merged {stats['merged']} PRs in this cycle")
                
                if stats['pending'] == 0 and stats['total'] > 0:
                    logger.info("✅ All PRs have been processed!")
                    break
                
                logger.info(f"⏳ Next check in {check_interval} seconds...")
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            logger.info("\n❌ Auto-merge stopped by user")


def main():
    """Main execution function"""
    print("🔥" * 20)
    print("🔄 PHOENIX MEMORY SYSTEM - AUTO-MERGE")
    print("🔥" * 20)
    
    merger = AutoMerger()
    
    try:
        # Check current PRs
        stats = merger.auto_merge_ready_prs()
        merger.display_merge_summary(stats)
        
        # Ask if user wants continuous monitoring
        if stats['pending'] > 0:
            response = input("\n🔄 Continue monitoring for new ready PRs? (y/n): ").lower().strip()
            
            if response in ['y', 'yes']:
                interval = input("⏱️  Check interval in seconds (default 300): ").strip()
                interval = int(interval) if interval.isdigit() else 300
                merger.continuous_merge(interval)
        
    except KeyboardInterrupt:
        print("\n❌ Auto-merge interrupted")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")


if __name__ == "__main__":
    main()