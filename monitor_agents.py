#!/usr/bin/env python3
"""
Monitor Background Agent Progress
Real-time dashboard for Phoenix Memory System build progress
"""

import requests
import time
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AgentMonitor:
    """Monitor background agent progress and PR status"""
    
    def __init__(self, config_path="background-agents-config.yaml"):
        self.config = self._load_config(config_path)
        self.github_api = "https://api.github.com"
        self.repo = self._get_repo_name()
        self.last_check = None
        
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
            return "gmalone/phoenix-memory-system"  # fallback
    
    def check_pr_status(self) -> List[Dict]:
        """Check status of all agent PRs"""
        try:
            url = f"{self.github_api}/repos/{self.repo}/pulls"
            headers = {'Accept': 'application/vnd.github.v3+json'}
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                pulls = response.json()
                agent_prs = [pr for pr in pulls if "Agent" in pr.get('title', '')]
                return agent_prs
            else:
                logger.warning(f"GitHub API returned status {response.status_code}")
                return []
                
        except Exception as e:
            logger.error(f"Failed to check PR status: {e}")
            return []
    
    def check_branch_status(self) -> Dict[str, str]:
        """Check status of agent branches"""
        branch_status = {}
        
        try:
            url = f"{self.github_api}/repos/{self.repo}/branches"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                branches = response.json()
                agent_branches = [b for b in branches if b['name'].startswith('agent-')]
                
                for branch in agent_branches:
                    branch_status[branch['name']] = 'active'
                    
        except Exception as e:
            logger.error(f"Failed to check branch status: {e}")
            
        return branch_status
    
    def get_module_completion_status(self) -> Dict[str, str]:
        """Estimate module completion status based on PR activity"""
        prs = self.check_pr_status()
        
        module_status = {}
        assignments = self.config.get('phoenix_background_agents', {}).get('assignments', {})
        
        for agent_key, agent_config in assignments.items():
            agent_num = agent_key.split('_')[1]
            modules = agent_config.get('modules', [])
            
            # Find corresponding PR
            agent_pr = next((pr for pr in prs if f"Agent {agent_num}" in pr.get('title', '')), None)
            
            if agent_pr:
                if agent_pr.get('state') == 'closed' and agent_pr.get('merged_at'):
                    status = 'completed'
                elif agent_pr.get('state') == 'open':
                    status = 'in_progress'
                else:
                    status = 'pending'
            else:
                status = 'not_started'
            
            for module in modules:
                module_status[module] = status
                
        return module_status
    
    def display_dashboard(self):
        """Display real-time monitoring dashboard"""
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        print("\n" + "=" * 80)
        print("📊 PHOENIX MEMORY SYSTEM - AGENT STATUS DASHBOARD")
        print("=" * 80)
        print(f"🕐 Time: {current_time}")
        print("-" * 80)
        
        # Check PR status
        prs = self.check_pr_status()
        branches = self.check_branch_status()
        modules = self.get_module_completion_status()
        
        # Display PR status
        print("🔄 PULL REQUEST STATUS:")
        if prs:
            for pr in prs:
                status_icon = "✅" if pr.get('state') == 'closed' and pr.get('merged_at') else \
                             "🔄" if pr.get('state') == 'open' else "⏳"
                print(f"  {status_icon} {pr['title']}")
                print(f"     Branch: {pr['head']['ref']} | State: {pr['state']}")
        else:
            print("  ⏳ No agent PRs found yet...")
        
        print("\n📋 MODULE COMPLETION STATUS:")
        
        # Group modules by category
        categories = {
            'Data Foundation': [m for m in modules.keys() if m.startswith('DF-')],
            'AI Intelligence': [m for m in modules.keys() if m.startswith('AI-')],
            'User Interfaces': [m for m in modules.keys() if m.startswith('UI-')],
            'Engines': [m for m in modules.keys() if m.startswith('EN-')],
            'Integration': [m for m in modules.keys() if m.startswith('IT-')]
        }
        
        for category, module_list in categories.items():
            if module_list:
                completed = sum(1 for m in module_list if modules.get(m) == 'completed')
                in_progress = sum(1 for m in module_list if modules.get(m) == 'in_progress')
                total = len(module_list)
                
                print(f"\n  {category}:")
                print(f"    ✅ Completed: {completed}/{total}")
                print(f"    🔄 In Progress: {in_progress}/{total}")
                print(f"    ⏳ Pending: {total - completed - in_progress}/{total}")
        
        # Overall progress
        total_modules = len(modules)
        completed_modules = sum(1 for status in modules.values() if status == 'completed')
        in_progress_modules = sum(1 for status in modules.values() if status == 'in_progress')
        
        progress_percent = (completed_modules / total_modules * 100) if total_modules > 0 else 0
        
        print(f"\n📊 OVERALL PROGRESS:")
        print(f"  🎯 Total Modules: {total_modules}")
        print(f"  ✅ Completed: {completed_modules} ({progress_percent:.1f}%)")
        print(f"  🔄 In Progress: {in_progress_modules}")
        print(f"  ⏳ Remaining: {total_modules - completed_modules - in_progress_modules}")
        
        # Progress bar
        bar_length = 50
        filled_length = int(bar_length * progress_percent / 100)
        bar = '█' * filled_length + '░' * (bar_length - filled_length)
        print(f"  Progress: |{bar}| {progress_percent:.1f}%")
        
        print("\n🔗 USEFUL LINKS:")
        print(f"  📋 Repository: https://github.com/{self.repo}")
        print(f"  🔄 Pull Requests: https://github.com/{self.repo}/pulls")
        print(f"  🌿 Branches: https://github.com/{self.repo}/branches")
        
        print("=" * 80)
        
        self.last_check = datetime.now()
    
    def save_status_report(self):
        """Save current status to file"""
        status_data = {
            'timestamp': datetime.now().isoformat(),
            'prs': self.check_pr_status(),
            'branches': self.check_branch_status(),
            'modules': self.get_module_completion_status(),
            'repo': self.repo
        }
        
        with open('agent_status_report.json', 'w') as f:
            json.dump(status_data, f, indent=2)
    
    def continuous_monitor(self, refresh_interval: int = 30):
        """Run continuous monitoring"""
        print("🎯 Starting continuous monitoring...")
        print(f"🔄 Refresh interval: {refresh_interval} seconds")
        print("❌ Press Ctrl+C to stop monitoring")
        
        try:
            while True:
                self.display_dashboard()
                self.save_status_report()
                
                print(f"\n⏳ Next update in {refresh_interval} seconds...")
                time.sleep(refresh_interval)
                
        except KeyboardInterrupt:
            print("\n❌ Monitoring stopped by user")
        except Exception as e:
            logger.error(f"Monitoring error: {e}")


def main():
    """Main execution function"""
    print("🔥" * 20)
    print("📊 PHOENIX MEMORY SYSTEM - AGENT MONITOR")
    print("🔥" * 20)
    
    monitor = AgentMonitor()
    
    try:
        # Show current status
        monitor.display_dashboard()
        
        # Ask if user wants continuous monitoring
        response = input("\n🔄 Start continuous monitoring? (y/n): ").lower().strip()
        
        if response in ['y', 'yes']:
            interval = input("⏱️  Refresh interval in seconds (default 30): ").strip()
            interval = int(interval) if interval.isdigit() else 30
            monitor.continuous_monitor(interval)
        else:
            print("📄 Single status check completed")
            monitor.save_status_report()
            
    except KeyboardInterrupt:
        print("\n❌ Monitoring interrupted")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")


if __name__ == "__main__":
    main()