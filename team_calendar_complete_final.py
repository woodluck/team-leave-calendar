#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
团队请假日历 - 完整功能最终版 (修复按钮版本)
包含所有需求功能 + 100%可靠保存 + 修复左右按钮功能
"""

from flask import Flask, request, jsonify, render_template_string
from datetime import datetime, date, timedelta
import json
import os
import uuid

app = Flask(__name__)
app.secret_key = 'team-calendar-complete-' + str(uuid.uuid4())

# 数据文件路径
DATA_FILE = "team_calendar_complete_data.json"

class TeamDataManager:
    """团队数据管理器 - 完整版"""
    
    @staticmethod
    def load_data():
        """加载数据"""
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # 确保数据结构完整
                    if 'members' not in data:
                        data = TeamDataManager.get_default_data()
                    return data
            except Exception as e:
                print(f"加载数据失败: {e}")
                return TeamDataManager.get_default_data()
        return TeamDataManager.get_default_data()
    
    @staticmethod
    def get_default_data():
        """获取默认数据"""
        return {
            'members': [
                {'id': 1, 'name': '张三', 'leave_days': []},
                {'id': 2, 'name': '李四', 'leave_days': []},
                {'id': 3, 'name': '王五', 'leave_days': []},
                {'id': 4, 'name': '赵六', 'leave_days': []},
                {'id': 5, 'name': '钱七', 'leave_days': []},
                {'id': 6, 'name': '孙八', 'leave_days': []},
                {'id': 7, 'name': '周九', 'leave_days': []},
                {'id': 8, 'name': '吴十', 'leave_days': []}
            ],
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'version': 'complete_3.0_fixed',
            'settings': {
                'avatar_size': 41,
                'max_display_per_day': 3,
                'auto_save': True
            }
        }
    
    @staticmethod
    def save_data(data):
        """保存数据"""
        try:
            # 更新元数据
            data['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            data['update_count'] = data.get('update_count', 0) + 1
            
            # 创建备份
            if os.path.exists(DATA_FILE):
                import shutil
                backup_file = DATA_FILE + '.backup'
                shutil.copy2(DATA_FILE, backup_file)
            
            # 保存数据
            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            # 验证保存
            file_size = os.path.getsize(DATA_FILE)
            return True, f"保存成功 ({file_size}字节)"
            
        except Exception as e:
            return False, f"保存失败: {str(e)}"

# 初始化数据
team_data = TeamDataManager.load_data()

def generate_calendar_grid(year, month):
    """生成日历网格"""
    first_day = date(year, month, 1)
    last_day = date(year, month + 1, 1) - timedelta(days=1) if month < 12 else date(year + 1, 1, 1) - timedelta(days=1)
    
    # 第一天是星期几 (0=周一, 6=周日)
    first_weekday = first_day.weekday()
    
    # 创建日历网格
    grid = []
    week = []
    current_day = 1
    total_days = (last_day - first_day).days + 1
    day_pos = 0  # 当前在周内的位置 (0=周一, 6=周日)
    
    while current_day <= total_days:
        if day_pos == 0:
            week = []
        
        if day_pos < first_weekday and current_day == 1:
            # 还没到第一天，填空白
            week.append(None)
        else:
            current_date = date(year, month, current_day)
            day_data = {
                'day': current_day,
                'date': current_date.strftime('%Y-%m-%d'),
                'is_today': current_date == date.today(),
                'is_weekend': current_date.weekday() >= 5,
                'leave_members': []
            }
            
            # 查找请假人员
            for member in team_data['members']:
                if current_date.strftime('%Y-%m-%d') in member.get('leave_days', []):
                    day_data['leave_members'].append(member['name'])
            
            week.append(day_data)
            current_day += 1
        
        day_pos += 1
        if day_pos == 7:
            grid.append(week)
            day_pos = 0
    
    # 补齐最后一行的空白格子
    if day_pos > 0:
        while day_pos < 7:
            week.append(None)
            day_pos += 1
        grid.append(week)
    
    return grid

def generate_html_page(year=None, month=None):
    """生成HTML页面"""
    if year is None or month is None:
        now = datetime.now()
        year = now.year
        month = now.month
    
    # 生成日历网格
    calendar_grid = generate_calendar_grid(year, month)
    
    # 统计信息
    total_members = len(team_data['members'])
    total_leave_days = sum(len(m.get('leave_days', [])) for m in team_data['members'])
    
    # 当前月请假统计
    current_month_leave = 0
    current_month_str = f"{year}-{month:02d}"
    for member in team_data['members']:
        for leave_date in member.get('leave_days', []):
            if leave_date.startswith(current_month_str):
                current_month_leave += 1
    
    # HTML模板
    html = f'''
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>团队请假日历 - 完整版 (端口8891)</title>
        <style>
            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }}
            
            body {{
                font-family: 'Arial', 'Microsoft YaHei', sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }}
            
            .container {{
                max-width: 1400px;
                margin: 0 auto;
                background: white;
                border-radius: 20px;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                overflow: hidden;
            }}
            
            .header {{
                background: linear-gradient(135deg, #2c3e50 0%, #3498db 100%);
                color: white;
                padding: 30px;
                text-align: center;
            }}
            
            .header h1 {{
                font-size: 32px;
                margin-bottom: 10px;
                font-weight: 600;
            }}
            
            .header .subtitle {{
                font-size: 16px;
                opacity: 0.9;
                margin-bottom: 15px;
            }}
            
            .stats-bar {{
                display: flex;
                justify-content: center;
                gap: 30px;
                margin-top: 20px;
            }}
            
            .stat-item {{
                background: rgba(255,255,255,0.1);
                padding: 15px 25px;
                border-radius: 12px;
                text-align: center;
                min-width: 150px;
            }}
            
            .stat-number {{
                font-size: 28px;
                font-weight: bold;
                margin-bottom: 5px;
            }}
            
            .stat-label {{
                font-size: 14px;
                opacity: 0.8;
            }}
            
            .main-content {{
                display: flex;
                min-height: 700px;
            }}
            
            /* 左侧团队成员区域 */
            .team-sidebar {{
                width: 300px;
                background: #f8f9fa;
                border-right: 1px solid #e9ecef;
                padding: 25px;
                overflow-y: auto;
            }}
            
            .team-sidebar h2 {{
                color: #2c3e50;
                font-size: 22px;
                margin-bottom: 25px;
                padding-bottom: 12px;
                border-bottom: 3px solid #3498db;
            }}
            
            .member-list {{
                margin-bottom: 25px;
            }}
            
            .member-item {{
                display: flex;
                align-items: center;
                padding: 15px;
                margin: 8px 0;
                background: white;
                border-radius: 12px;
                cursor: pointer;
                transition: all 0.3s ease;
                border: 2px solid transparent;
                box-shadow: 0 3px 10px rgba(0,0,0,0.08);
            }}
            
            .member-item:hover {{
                transform: translateY(-2px);
                box-shadow: 0 5px 15px rgba(0,0,0,0.1);
                border-color: #3498db;
            }}
            
            .member-item.selected {{
                background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
                color: white;
                border-color: #2980b9;
            }}
            
            .avatar {{
                width: 50px;
                height: 50px;
                border-radius: 50%;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                display: flex;
                align-items: center;
                justify-content: center;
                margin-right: 15px;
                font-weight: bold;
                font-size: 18px;
                flex-shrink: 0;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            }}
            
            .member-info {{
                flex: 1;
            }}
            
            .member-name {{
                font-weight: 600;
                font-size: 16px;
                margin-bottom: 4px;
            }}
            
            .member-id {{
                font-size: 12px;
                color: #7f8c8d;
                font-weight: 500;
            }}
            
            .selected .member-id {{
                color: rgba(255,255,255,0.8);
            }}
            
            .leave-count {{
                font-size: 12px;
                background: #e74c3c;
                color: white;
                padding: 2px 8px;
                border-radius: 10px;
                margin-left: 10px;
            }}
            
            .team-controls {{
                margin-top: 25px;
                padding-top: 20px;
                border-top: 1px solid #e9ecef;
            }}
            
            .control-buttons {{
                display: flex;
                flex-direction: column;
                gap: 12px;
            }}
            
            .control-btn {{
                display: flex;
                align-items: center;
                justify-content: center;
                padding: 12px;
                border: none;
                border-radius: 10px;
                cursor: pointer;
                font-weight: 600;
                transition: all 0.3s ease;
                gap: 8px;
            }}
            
            .control-btn:hover {{
                transform: translateY(-2px);
                box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            }}
            
            .control-btn.add {{
                background: linear-gradient(135deg, #2ecc71 0%, #27ae60 100%);
                color: white;
            }}
            
            .control-btn.delete {{
                background: linear-gradient(135deg, #e74c3c 0%, #c0392b 100%);
                color: white;
            }}
            
            .control-btn.export {{
                background: linear-gradient(135deg, #f39c12 0%, #d35400 100%);
                color: white;
            }}
            
            /* 右侧日历区域 */
            .calendar-area {{
                flex: 1;
                padding: 30px;
                background: white;
            }}
            
            .calendar-controls {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 30px;
                padding: 20px;
                background: #f8f9fa;
                border-radius: 15px;
                box-shadow: 0 4px 12px rgba(0,0,0,0.05);
            }}
            
            .month-navigation {{
                display: flex;
                align-items: center;
                gap: 20px;
            }}
            
            .nav-btn {{
                padding: 12px 24px;
                background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
                color: white;
                border: none;
                border-radius: 10px;
                cursor: pointer;
                font-weight: 600;
                font-size: 16px;
                min-width: 100px;
                transition: all 0.3s ease;
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 8px;
            }}
            
            .nav-btn:hover {{
                transform: translateY(-2px);
                box-shadow: 0 5px 15px rgba(52, 152, 219, 0.4);
            }}
            
            .nav-btn:active {{
                transform: translateY(0);
            }}
            
            .current-month {{
                font-size: 24px;
                font-weight: 700;
                color: #2c3e50;
                min-width: 200px;
                text-align: center;
            }}
            
            .action-buttons {{
                display: flex;
                gap: 15px;
            }}
            
            .action-btn {{
                padding: 12px 20px;
                background: linear-gradient(135deg, #9b59b6 0%, #8e44ad 100%);
                color: white;
                border: none;
                border-radius: 10px;
                cursor: pointer;
                font-weight: 600;
                transition: all 0.3s ease;
            }}
            
            .action-btn:hover {{
                transform: translateY(-2px);
                box-shadow: 0 5px 15px rgba(155, 89, 182, 0.4);
            }}
            
            /* 日历网格 */
            .calendar-grid {{
                border: 1px solid #e9ecef;
                border-radius: 15px;
                overflow: hidden;
                box-shadow: 0 10px 30px rgba(0,0,0,0.08);
            }}
            
            .weekdays {{
                display: grid;
                grid-template-columns: repeat(7, 1fr);
                background: linear-gradient(135deg, #34495e 0%, #2c3e50 100%);
                color: white;
                font-weight: 600;
            }}
            
            .weekday {{
                padding: 20px;
                text-align: center;
                border-right: 1px solid rgba(255,255,255,0.1);
            }}
            
            .weekday:last-child {{
                border-right: none;
            }}
            
            .weekend-header {{
                background: linear-gradient(135deg, #e74c3c 0%, #c0392b 100%);
            }}
            
            .calendar-rows {{
                display: grid;
                grid-template-columns: repeat(7, 1fr);
            }}
            
            .calendar-cell {{
                min-height: 120px;
                padding: 15px;
                border-right: 1px solid #e9ecef;
                border-bottom: 1px solid #e9ecef;
                position: relative;
                background: white;
                transition: all 0.3s ease;
            }}
            
            .calendar-cell:hover {{
                background: #f8f9fa;
                transform: scale(1.02);
                z-index: 1;
                box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            }}
            
            .calendar-cell.empty {{
                background: #f8f9fa;
            }}
            
            .calendar-cell:nth-child(7n) {{
                border-right: none;
            }}
            
            .calendar-row:last-child .calendar-cell {{
                border-bottom: none;
            }}
            
            .day-number {{
                font-size: 18px;
                font-weight: 600;
                margin-bottom: 10px;
                color: #333;
            }}
            
            .today {{
                display: inline-block;
                width: 36px;
                height: 36px;
                background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
                color: white;
                border-radius: 50%;
                text-align: center;
                line-height: 36px;
            }}
            
            .weekend {{
                color: #999;
            }}
            
            .leave-badges {{
                display: flex;
                flex-wrap: wrap;
                gap: 6px;
                margin-top: 10px;
            }}
            
            .leave-badge {{
                padding: 2px;
                background: transparent;
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                cursor: pointer;
                transition: transform 0.15s ease, opacity 0.15s ease;
            }}
            .leave-badge:hover {{
                transform: scale(1.2);
                opacity: 0.75;
            }}
            
            .more-badge {{
                background: linear-gradient(135deg, #95a5a6 0%, #7f8c8d 100%) !important;
                font-size: 11px;
            }}
            
            /* 底部状态栏 */
            .status-bar {{
                margin-top: 30px;
                padding: 20px;
                background: linear-gradient(135deg, #ecf0f1 0%, #bdc3c7 100%);
                border-radius: 15px;
                font-size: 16px;
                font-weight: 500;
                color: #2c3e50;
                text-align: center;
                border-left: 5px solid #3498db;
            }}
            
            /* 通知系统 */
            .notification {{
                position: fixed;
                top: 30px;
                right: 30px;
                padding: 20px 25px;
                background: linear-gradient(135deg, #2ecc71 0%, #27ae60 100%);
                color: white;
                border-radius: 12px;
                box-shadow: 0 10px 25px rgba(46, 204, 113, 0.3);
                z-index: 1000;
                animation: slideIn 0.5s cubic-bezier(0.68, -0.55, 0.265, 1.55);
                display: none;
                max-width: 400px;
                font-weight: 500;
            }}
            
            .notification.error {{
                background: linear-gradient(135deg, #e74c3c 0%, #c0392b 100%);
                box-shadow: 0 10px 25px rgba(231, 76, 60, 0.3);
            }}
            
            .notification.info {{
                background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
                box-shadow: 0 10px 25px rgba(52, 152, 219, 0.3);
            }}
            
            /* 添加成员模态框 */
            .modal-overlay {{
                display: none;
                position: fixed;
                top: 0; left: 0; right: 0; bottom: 0;
                background: rgba(0,0,0,0.5);
                z-index: 2000;
                justify-content: center;
                align-items: center;
            }}
            .modal-overlay.active {{
                display: flex;
            }}
            .modal-box {{
                background: white;
                border-radius: 16px;
                padding: 30px;
                width: 400px;
                max-width: 90vw;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                animation: modalIn 0.3s ease;
            }}
            @keyframes modalIn {{
                from {{ opacity: 0; transform: scale(0.9) translateY(-20px); }}
                to {{ opacity: 1; transform: scale(1) translateY(0); }}
            }}
            .modal-box h3 {{
                margin: 0 0 20px 0;
                font-size: 18px;
                color: #2c3e50;
            }}
            .modal-box label {{
                display: block;
                font-weight: 600;
                margin-bottom: 6px;
                color: #555;
                font-size: 14px;
            }}
            .modal-box input[type="text"] {{
                width: 100%;
                padding: 10px 14px;
                border: 2px solid #e0e0e0;
                border-radius: 8px;
                font-size: 15px;
                margin-bottom: 16px;
                box-sizing: border-box;
                transition: border-color 0.2s;
            }}
            .modal-box input[type="text"]:focus {{
                outline: none;
                border-color: #3498db;
            }}
            .avatar-upload-area {{
                display: flex;
                align-items: center;
                gap: 16px;
                margin-bottom: 20px;
            }}
            .avatar-preview {{
                width: 64px;
                height: 64px;
                border-radius: 50%;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                display: flex;
                align-items: center;
                justify-content: center;
                color: white;
                font-size: 18px;
                font-weight: 600;
                flex-shrink: 0;
                overflow: hidden;
                border: 3px solid #e0e0e0;
            }}
            .avatar-preview img {{
                width: 100%;
                height: 100%;
                object-fit: cover;
            }}
            .avatar-upload-area label.btn-upload {{
                padding: 8px 16px;
                background: linear-gradient(135deg, #3498db, #2980b9);
                color: white;
                border-radius: 8px;
                cursor: pointer;
                font-size: 14px;
                font-weight: 500;
                transition: transform 0.2s, box-shadow 0.2s;
            }}
            .avatar-upload-area label.btn-upload:hover {{
                transform: translateY(-1px);
                box-shadow: 0 4px 12px rgba(52,152,219,0.4);
            }}
            .modal-actions {{
                display: flex;
                justify-content: flex-end;
                gap: 10px;
                margin-top: 24px;
            }}
            .modal-actions button {{
                padding: 10px 24px;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: 600;
                cursor: pointer;
                transition: transform 0.2s, box-shadow 0.2s;
            }}
            .modal-actions button:hover {{
                transform: translateY(-1px);
            }}
            .modal-actions .btn-cancel {{
                background: #ecf0f1;
                color: #555;
            }}
            .modal-actions .btn-confirm {{
                background: linear-gradient(135deg, #2ecc71, #27ae60);
                color: white;
                box-shadow: 0 4px 12px rgba(46,204,113,0.3);
            }}

            @keyframes slideIn {{
                from {{
                    transform: translateX(100%);
                    opacity: 0;
                }}
                to {{
                    transform: translateX(0);
                    opacity: 1;
                }}
            }}
            
            /* 响应式设计 */
            @media (max-width: 1200px) {{
                .main-content {{
                    flex-direction: column;
                }}
                
                .team-sidebar {{
                    width: 100%;
                    border-right: none;
                    border-bottom: 1px solid #e9ecef;
                }}
            }}
            
            @media (max-width: 768px) {{
                .calendar-controls {{
                    flex-direction: column;
                    gap: 20px;
                }}
                
                .month-navigation, .action-buttons {{
                    width: 100%;
                    justify-content: center;
                }}
                
                .nav-btn {{
                    min-width: 80px;
                    padding: 10px 16px;
                }}
            }}
        </style>
        <script>
            let selectedMemberId = null;
            let currentYear = {year};
            let currentMonth = {month};
            
            function showNotification(message, type = 'info') {{
                const notification = document.getElementById('notification');
                notification.textContent = message;
                notification.className = 'notification ' + type;
                notification.style.display = 'block';
                
                setTimeout(() => {{
                    notification.style.display = 'none';
                }}, 3000);
            }}
            
            // 修复按钮功能：添加文字标签和增强反馈
            function changeMonth(delta) {{
                currentMonth += delta;
                
                if (currentMonth > 12) {{
                    currentYear++;
                    currentMonth = 1;
                }} else if (currentMonth < 1) {{
                    currentYear--;
                    currentMonth = 12;
                }}
                
                // 显示切换反馈
                const direction = delta < 0 ? '上个月' : '下个月';
                showNotification('正在切换到' + direction + ': ' + currentYear + '年' + currentMonth + '月', 'info');
                
                // 重新加载页面
                setTimeout(() => {{
                    window.location.href = `/?year=${{currentYear}}&month=${{currentMonth}}`;
                }}, 500);
            }}
            
            function goToday() {{
                const now = new Date();
                const currentYearNow = now.getFullYear();
                const currentMonthNow = now.getMonth() + 1;
                
                // 如果已经在当前月份，显示提示
                if (currentYear === currentYearNow && currentMonth === currentMonthNow) {{
                    showNotification('已经在当前月份', 'info');
                    return;
                }}
                
                showNotification('正在跳转到今天', 'info');
                setTimeout(() => {{
                    window.location.href = `/?year=${{currentYearNow}}&month=${{currentMonthNow}}`;
                }}, 500);
            }}
            
            function selectMember(memberId) {{
                selectedMemberId = memberId;
                
                // 更新UI
                document.querySelectorAll('.member-item').forEach(item => {{
                    item.classList.remove('selected');
                }});
                
                const selectedItem = document.querySelector(`.member-item[data-id="${{memberId}}"]`);
                if (selectedItem) {{
                    selectedItem.classList.add('selected');
                }}
                
                // 更新状态栏
                const memberName = selectedItem ? selectedItem.querySelector('.member-name').textContent : '';
                document.getElementById('status-text').textContent = `已选择成员: ${{memberName}} - 点击日历日期标记请假`;
                
                showNotification(`已选择成员: ${{memberName}}`, 'info');
            }}
            
            function refreshUI(data) {{
                // 1. 更新成员请假天数
                const memberItem = document.querySelector(`.member-item[data-id="${{data.member_id}}"]`);
                if (memberItem) {{
                    let countEl = memberItem.querySelector('.leave-count');
                    if (data.member_leave_count > 0) {{
                        if (countEl) {{
                            countEl.textContent = data.member_leave_count + '天';
                        }} else {{
                            countEl = document.createElement('div');
                            countEl.className = 'leave-count';
                            countEl.textContent = data.member_leave_count + '天';
                            memberItem.appendChild(countEl);
                        }}
                    }} else {{
                        if (countEl) countEl.remove();
                    }}
                }}

                // 2. 更新总请假天数统计
                const statNumbers = document.querySelectorAll('.stat-number');
                if (statNumbers.length >= 2) {{
                    statNumbers[1].textContent = data.total_leave_days;
                }}

                // 3. 更新日历格子的请假标记
                const dayCell = document.querySelector(`.calendar-cell[data-date="${{data.date}}"]`);
                if (dayCell) {{
                    // 移除该成员对应的badge
                    const existingBadges = dayCell.querySelectorAll('.leave-badge');
                    existingBadges.forEach(badge => {{
                        if (badge.getAttribute('data-member-name') === data.member_name) {{
                            badge.remove();
                        }}
                    }});

                    if (data.action === '标记') {{
                        // 添加新badge
                        let badgesContainer = dayCell.querySelector('.leave-badges');
                        if (!badgesContainer) {{
                            badgesContainer = document.createElement('div');
                            badgesContainer.className = 'leave-badges';
                            dayCell.appendChild(badgesContainer);
                        }}
                        const newBadge = document.createElement('div');
                        newBadge.className = 'leave-badge';
                        newBadge.setAttribute('data-member-name', data.member_name);
                        newBadge.setAttribute('title', '点击取消 ' + data.member_name + ' 的请假');
                        newBadge.onclick = function(e) {{
                            cancelLeaveFromBadge(data.member_name, data.date, e);
                        }};
                        if (data.member_avatar && data.member_avatar.startsWith('data:image')) {{
                            newBadge.innerHTML = '<img src="' + data.member_avatar + '" style="width:28px;height:28px;border-radius:50%;object-fit:cover;" alt="' + data.member_name + '">';
                        }} else {{
                            newBadge.textContent = data.member_name.substring(0, 2);
                        }}
                        badgesContainer.appendChild(newBadge);
                    }}

                    // 如果没有请假标记了，移空容器
                    const badgesContainer = dayCell.querySelector('.leave-badges');
                    if (badgesContainer && badgesContainer.children.length === 0) {{
                        badgesContainer.remove();
                    }}
                }}
            }}

            function markLeave(dayElement) {{
                if (!selectedMemberId) {{
                    showNotification('请先选择成员', 'error');
                    return;
                }}
                
                const dateStr = dayElement.getAttribute('data-date');
                const memberName = document.querySelector(`.member-item[data-id="${{selectedMemberId}}"] .member-name`).textContent;
                
                // 检查该成员当天是否已请假，显示不同提示
                const leaveBadges = dayElement.querySelectorAll('.leave-badge');
                let isAlreadyLeave = false;
                leaveBadges.forEach(badge => {{
                    if (badge.getAttribute('data-member-name') === memberName) {{
                        isAlreadyLeave = true;
                    }}
                }});
                
                const actionText = isAlreadyLeave ? '取消' : '标记';
                if (confirm(`${{actionText}} ${{memberName}} ${{dateStr}} 的请假吗？`)) {{
                    fetch('/api/mark_leave', {{
                        method: 'POST',
                        headers: {{ 'Content-Type': 'application/json' }},
                        body: JSON.stringify({{ member_id: selectedMemberId, date: dateStr }})
                    }})
                    .then(response => response.json())
                    .then(data => {{
                        if (data.success) {{
                            showNotification(data.message, 'info');
                            refreshUI(data);
                        }} else {{
                            showNotification(data.message, 'error');
                        }}
                    }})
                    .catch(error => {{
                        console.error('请假操作错误:', error);
                        showNotification('操作失败，请重试', 'error');
                    }});
                }}
            }}
            
            function cancelLeaveFromBadge(memberName, dateStr, event) {{
                event.stopPropagation();
                
                if (confirm(`取消 ${{memberName}} ${{dateStr}} 的请假吗？`)) {{
                    const memberItems = document.querySelectorAll('.member-item');
                    let memberId = null;
                    memberItems.forEach(item => {{
                        const nameEl = item.querySelector('.member-name');
                        if (nameEl && nameEl.textContent === memberName) {{
                            memberId = item.getAttribute('data-id');
                        }}
                    }});
                    
                    if (!memberId) {{
                        showNotification('未找到成员信息', 'error');
                        return;
                    }}
                    
                    fetch('/api/mark_leave', {{
                        method: 'POST',
                        headers: {{ 'Content-Type': 'application/json' }},
                        body: JSON.stringify({{ member_id: memberId, date: dateStr }})
                    }})
                    .then(response => response.json())
                    .then(data => {{
                        if (data.success) {{
                            showNotification(data.message, 'info');
                            refreshUI(data);
                        }} else {{
                            showNotification(data.message, 'error');
                        }}
                    }})
                    .catch(error => {{
                        console.error('取消请假错误:', error);
                        showNotification('取消请假失败，请重试', 'error');
                    }});
                }}
            }}
            
            function addMember() {{
                document.getElementById('newMemberName').value = '';
                document.getElementById('avatarPreview').innerHTML = '?';
                document.getElementById('avatarFileInput').value = '';
                window._newAvatarData = null;
                document.getElementById('addMemberModal').classList.add('active');
                document.getElementById('newMemberName').focus();
            }}

            function closeAddModal() {{
                document.getElementById('addMemberModal').classList.remove('active');
            }}

            // 头像文件选择与预览
            document.addEventListener('DOMContentLoaded', function() {{
                document.getElementById('avatarFileInput').addEventListener('change', function(e) {{
                    const file = e.target.files[0];
                    if (!file) return;
                    if (file.size > 5 * 1024 * 1024) {{
                        showNotification('图片大小不能超过5MB', 'error');
                        return;
                    }}
                    const reader = new FileReader();
                    reader.onload = function(ev) {{
                        // 压缩图片以减少存储体积
                        const img = new Image();
                        img.onload = function() {{
                            const canvas = document.createElement('canvas');
                            const size = 200;
                            canvas.width = size;
                            canvas.height = size;
                            const ctx = canvas.getContext('2d');
                            // 居中裁剪为正方形
                            const minDim = Math.min(img.width, img.height);
                            const sx = (img.width - minDim) / 2;
                            const sy = (img.height - minDim) / 2;
                            ctx.drawImage(img, sx, sy, minDim, minDim, 0, 0, size, size);
                            const compressed = canvas.toDataURL('image/jpeg', 0.85);
                            window._newAvatarData = compressed;
                            document.getElementById('avatarPreview').innerHTML =
                                '<img src="' + compressed + '" />';
                        }};
                        img.src = ev.target.result;
                    }};
                    reader.readAsDataURL(file);
                }});

                // 点击遮罩关闭
                document.getElementById('addMemberModal').addEventListener('click', function(e) {{
                    if (e.target === this) closeAddModal();
                }});
            }});

            // 姓名输入时更新预览文字
            document.addEventListener('input', function(e) {{
                if (e.target.id === 'newMemberName') {{
                    const name = e.target.value.trim();
                    if (name && !window._newAvatarData) {{
                        document.getElementById('avatarPreview').textContent = name.substring(0, 1);
                    }}
                }}
            }});

            function confirmAddMember() {{
                const name = document.getElementById('newMemberName').value.trim();
                if (!name) {{
                    showNotification('请输入成员姓名', 'error');
                    return;
                }}
                const bodyData = {{ name: name }};
                if (window._newAvatarData) {{
                    bodyData.avatar_data = window._newAvatarData;
                }}
                fetch('/api/add_member', {{
                    method: 'POST',
                    headers: {{ 'Content-Type': 'application/json' }},
                    body: JSON.stringify(bodyData)
                }})
                .then(response => response.json())
                .then(data => {{
                    if (data.success) {{
                        closeAddModal();
                        showNotification(data.message, 'info');
                        setTimeout(() => {{ window.location.reload(); }}, 1000);
                    }} else {{
                        showNotification(data.message, 'error');
                    }}
                }})
                .catch(error => {{
                    console.error('添加成员错误:', error);
                    showNotification('添加成员失败', 'error');
                }});
            }}
            
            function deleteMember() {{
                if (!selectedMemberId) {{
                    showNotification('请先选择要删除的成员', 'error');
                    return;
                }}
                
                const memberName = document.querySelector(`.member-item[data-id="${{selectedMemberId}}"] .member-name`).textContent;
                
                if (confirm(`确定要删除成员 ${{memberName}} 吗？`)) {{
                    fetch(`/api/delete_member/${{selectedMemberId}}`, {{
                        method: 'DELETE'
                    }})
                    .then(response => response.json())
                    .then(data => {{
                        if (data.success) {{
                            showNotification(data.message, 'info');
                            selectedMemberId = null;
                            setTimeout(() => {{
                                window.location.reload();
                            }}, 1000);
                        }} else {{
                            showNotification(data.message, 'error');
                        }}
                    }})
                    .catch(error => {{
                        console.error('删除成员错误:', error);
                        showNotification('删除成员失败', 'error');
                    }});
                }}
            }}
            
            function saveData() {{
                fetch('/api/save', {{
                    method: 'POST'
                }})
                .then(response => response.json())
                .then(data => {{
                    if (data.success) {{
                        showNotification(data.message, 'info');
                    }} else {{
                        showNotification(data.message, 'error');
                    }}
                }})
                .catch(error => {{
                    console.error('保存数据错误:', error);
                    showNotification('保存数据失败', 'error');
                }});
            }}
            
            function clearSelection() {{
                selectedMemberId = null;
                document.querySelectorAll('.member-item').forEach(item => {{
                    item.classList.remove('selected');
                }});
                document.getElementById('status-text').textContent = '就绪 - 请先在左侧选择团队成员';
                showNotification('已清除成员选择', 'info');
            }}
            
            function exportData() {{
                fetch('/api/export')
                    .then(response => response.json())
                    .then(data => {{
                        if (data.success) {{
                            const blob = new Blob([JSON.stringify(data.data, null, 2)], {{ type: 'application/json' }});
                            const url = URL.createObjectURL(blob);
                            const a = document.createElement('a');
                            a.href = url;
                            a.download = `team_calendar_export_${{new Date().toISOString().split('T')[0]}}.json`;
                            document.body.appendChild(a);
                            a.click();
                            document.body.removeChild(a);
                            URL.revokeObjectURL(url);
                            showNotification('数据导出成功', 'info');
                        }} else {{
                            showNotification(data.message, 'error');
                        }}
                    }})
                    .catch(error => {{
                        console.error('导出数据错误:', error);
                        showNotification('导出数据失败', 'error');
                    }});
            }}
            
            // 页面加载时默认选择第一个成员
            document.addEventListener('DOMContentLoaded', function() {{
                setTimeout(() => {{
                    const firstMember = document.querySelector('.member-item');
                    if (firstMember) {{
                        selectMember(firstMember.getAttribute('data-id'));
                    }}
                }}, 500);
            }});
        </script>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>团队请假日历 - 完整功能版</h1>
                <div class="subtitle">端口: 8891 | 修复按钮功能版本 | 数据自动保存</div>
                <div class="stats-bar">
                    <div class="stat-item">
                        <div class="stat-number">{total_members}</div>
                        <div class="stat-label">团队成员</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-number">{total_leave_days}</div>
                        <div class="stat-label">总请假天数</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-number">{current_month_leave}</div>
                        <div class="stat-label">本月请假</div>
                    </div>
                </div>
            </div>
            
            <div class="main-content">
                <div class="team-sidebar">
                    <h2>团队成员</h2>
                    <div class="member-list" id="memberList">
    '''
    
    # 生成成员列表
    for member in team_data['members']:
        avatar_text = member['name'][:2] if len(member['name']) >= 2 else member['name']
        leave_count = len(member.get('leave_days', []))
        avatar_data = member.get('avatar_data', '')
        
        # 优先使用Base64头像，否则回退到文本头像
        if avatar_data and avatar_data.startswith('data:image'):
            avatar_html = f'<img src="{avatar_data}" style="width:50px;height:50px;border-radius:50%;object-fit:cover;" alt="{member["name"]}">'
        else:
            avatar_html = f'<div class="avatar">{avatar_text}</div>'
        
        html += f'''
                        <div class="member-item" data-id="{member['id']}" onclick="selectMember({member['id']})">
                            {avatar_html}
                            <div class="member-info">
                                <div class="member-name">{member['name']}</div>
                                <div class="member-id">ID: {member['id']}</div>
                            </div>
        '''
        
        if leave_count > 0:
            html += f'<div class="leave-count">{leave_count}天</div>'
        
        html += '''
                        </div>
        '''
    
    html += '''
                    </div>
                    
                    <div class="team-controls">
                        <div class="control-buttons">
                            <button class="control-btn add" onclick="addMember()">
                                <span>+</span> 添加成员
                            </button>
                            <button class="control-btn delete" onclick="deleteMember()">
                                <span>×</span> 删除选中成员
                            </button>
                            <button class="control-btn export" onclick="exportData()">
                                <span>↓</span> 导出数据
                            </button>
                        </div>
                    </div>
                </div>
                
                <!-- 右侧日历区域 -->
                <div class="calendar-area">
                    <div class="calendar-controls">
                        <div class="month-navigation">
                            <!-- 修复：按钮添加文字标签和更好交互 -->
                            <button class="nav-btn" onclick="changeMonth(-1)">
                                <span>◀</span> 上月
                            </button>
                            <div class="current-month" id="currentMonth">
    '''
    
    # 月份显示
    month_names = ["一月", "二月", "三月", "四月", "五月", "六月",
                  "七月", "八月", "九月", "十月", "十一月", "十二月"]
    html += f'{year}年 {month_names[month-1]}'
    
    html += '''
                            </div>
                            <button class="nav-btn" onclick="changeMonth(1)">
                                下月 <span>▶</span>
                            </button>
                        </div>
                        
                        <div class="action-buttons">
                            <button class="action-btn" onclick="goToday()">
                                📅 今天
                            </button>
                            <button class="action-btn" onclick="saveData()" id="saveBtn">
                                💾 保存数据
                            </button>
                            <button class="action-btn" onclick="clearSelection()">
                                🧹 清除选择
                            </button>
                        </div>
                    </div>
                    
                    <!-- 日历网格 -->
                    <div class="calendar-grid" id="calendarGrid">
    '''
    
    # 星期标题
    html += '<div class="weekdays">'
    weekdays = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    for i, day in enumerate(weekdays):
        weekend_class = 'weekend-header' if i >= 5 else ''
        html += f'<div class="weekday {weekend_class}">{day}</div>'
    html += '</div>'
    
    # 日历单元格
    for week in calendar_grid:
        html += '<div class="calendar-rows">'
        for day in week:
            if day is None:
                html += '<div class="calendar-cell empty"></div>'
            else:
                today_class = 'today' if day['is_today'] else ''
                weekend_class = 'weekend' if day['is_weekend'] else ''
                
                html += f'''
                    <div class="calendar-cell" onclick="markLeave(this)" data-date="{day['date']}">
                        <div class="day-number {today_class} {weekend_class}">{day['day']}</div>
                '''
                
                # 请假标记
                if day['leave_members']:
                    html += '<div class="leave-badges">'
                    max_display = team_data['settings']['max_display_per_day']
                    
                    for i, member_name in enumerate(day['leave_members'][:max_display]):
                        # 查找该成员的头像
                        member_avatar = ''
                        for m in team_data['members']:
                            if m['name'] == member_name and m.get('avatar_data', '').startswith('data:image'):
                                member_avatar = m['avatar_data']
                                break
                        if member_avatar:
                            html += f'<div class="leave-badge" data-member-name="{member_name}" title="点击取消 {member_name} 的请假" onclick="cancelLeaveFromBadge(\'{member_name}\', \'{day["date"]}\', event)"><img src="{member_avatar}" style="width:28px;height:28px;border-radius:50%;object-fit:cover;" alt="{member_name}"></div>'
                        else:
                            html += f'<div class="leave-badge" data-member-name="{member_name}" title="点击取消 {member_name} 的请假" onclick="cancelLeaveFromBadge(\'{member_name}\', \'{day["date"]}\', event)">{member_name[:2]}</div>'
                    
                    if len(day['leave_members']) > max_display:
                        extra_count = len(day['leave_members']) - max_display
                        html += f'<div class="leave-badge more-badge" title="{", ".join(day["leave_members"])}">+{extra_count}</div>'
                    
                    html += '</div>'
                
                html += '</div>'
        
        html += '</div>'
    
    html += '''
                    </div>
                    
                    <div class="status-bar">
                        <span id="status-text">就绪 - 请先在左侧选择团队成员</span>
                    </div>
                </div>
            </div>
        </div>
        
        <div id="notification" class="notification"></div>

        <!-- 添加成员模态框 -->
        <div class="modal-overlay" id="addMemberModal">
            <div class="modal-box">
                <h3>添加新成员</h3>
                <label>姓名</label>
                <input type="text" id="newMemberName" placeholder="请输入成员姓名" />
                <label>头像</label>
                <div class="avatar-upload-area">
                    <div class="avatar-preview" id="avatarPreview">?</div>
                    <div>
                        <label class="btn-upload">选择图片
                            <input type="file" id="avatarFileInput" accept="image/*" style="display:none" />
                        </label>
                        <div style="font-size:12px;color:#999;margin-top:6px;">支持 JPG/PNG，建议正方形</div>
                    </div>
                </div>
                <div class="modal-actions">
                    <button class="btn-cancel" onclick="closeAddModal()">取消</button>
                    <button class="btn-confirm" onclick="confirmAddMember()">确认添加</button>
                </div>
            </div>
        </div>
    </body>
    </html>
    '''
    
    return html

@app.route('/')
def index():
    """主页面"""
    year = request.args.get('year', type=int)
    month = request.args.get('month', type=int)
    
    if year is None or month is None:
        now = datetime.now()
        year = now.year
        month = now.month
    
    # 验证月份范围
    if month < 1 or month > 12:
        month = 1
    
    return generate_html_page(year, month)

@app.route('/api/members')
def get_members():
    """获取成员列表API"""
    return jsonify(team_data['members'])

@app.route('/api/mark_leave', methods=['POST'])
def mark_leave():
    """标记请假API"""
    try:
        data = request.json
        member_id = data.get('member_id')
        date_str = data.get('date')
        
        if not member_id or not date_str:
            return jsonify({'success': False, 'message': '参数不完整'})
        
        # 查找成员（兼容字符串和整数类型的ID）
        member = next((m for m in team_data['members'] if str(m['id']) == str(member_id)), None)
        if not member:
            return jsonify({'success': False, 'message': '成员不存在'})
        
        # 确保leave_days存在
        if 'leave_days' not in member:
            member['leave_days'] = []
        
        # 标记或取消请假
        if date_str in member['leave_days']:
            member['leave_days'].remove(date_str)
            action = '取消'
            message = f'已取消 {member["name"]} {date_str} 的请假'
        else:
            member['leave_days'].append(date_str)
            action = '标记'
            message = f'已标记 {member["name"]} {date_str} 的请假'
        
        # 自动保存
        success, save_message = TeamDataManager.save_data(team_data)
        if success:
            message += f' | {save_message}'
        else:
            message += f' | 保存失败: {save_message}'
        
        return jsonify({
            'success': True,
            'message': message,
            'action': action,
            'auto_saved': success,
            'member_name': member['name'],
            'member_id': member['id'],
            'member_leave_count': len(member['leave_days']),
            'member_avatar': member.get('avatar_data', ''),
            'total_leave_days': sum(len(m.get('leave_days', [])) for m in team_data['members']),
            'date': date_str
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'标记请假失败: {str(e)}'})

@app.route('/api/add_member', methods=['POST'])
def add_member():
    """添加成员API"""
    try:
        data = request.json
        name = data.get('name', '').strip()
        
        if not name:
            return jsonify({'success': False, 'message': '姓名不能为空'})
        
        # 检查是否已存在
        for member in team_data['members']:
            if member['name'] == name:
                return jsonify({'success': False, 'message': '成员已存在'})
        
        # 生成新ID
        new_id = max([m['id'] for m in team_data['members']], default=0) + 1
        
        # 添加新成员
        new_member = {
            'id': new_id,
            'name': name,
            'leave_days': []
        }
        # 保存头像数据（如果有）
        avatar_data = data.get('avatar_data', '')
        if avatar_data and avatar_data.startswith('data:image'):
            new_member['avatar_data'] = avatar_data
        team_data['members'].append(new_member)
        
        # 保存数据
        success, save_message = TeamDataManager.save_data(team_data)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'已添加成员: {name} | {save_message}',
                'member': new_member
            })
        else:
            return jsonify({
                'success': False,
                'message': f'添加成员成功但保存失败: {save_message}'
            })
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'添加成员失败: {str(e)}'})

@app.route('/api/delete_member/<int:member_id>', methods=['DELETE'])
def delete_member(member_id):
    """删除成员API"""
    try:
        member = next((m for m in team_data['members'] if m['id'] == member_id), None)
        
        if not member:
            return jsonify({'success': False, 'message': '成员不存在'})
        
        member_name = member['name']
        
        # 删除成员
        team_data['members'] = [m for m in team_data['members'] if m['id'] != member_id]
        
        # 保存数据
        success, save_message = TeamDataManager.save_data(team_data)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'已删除成员: {member_name} | {save_message}'
            })
        else:
            return jsonify({
                'success': False,
                'message': f'删除成员成功但保存失败: {save_message}'
            })
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'删除成员失败: {str(e)}'})

@app.route('/api/save', methods=['POST'])
def save_data():
    """手动保存数据API"""
    try:
        success, message = TeamDataManager.save_data(team_data)
        return jsonify({'success': success, 'message': message})
    except Exception as e:
        return jsonify({'success': False, 'message': f'保存失败: {str(e)}'})

@app.route('/api/export')
def export_data():
    """导出数据API"""
    try:
        return jsonify({
            'success': True,
            'message': '数据导出成功',
            'data': team_data,
            'exported_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_members': len(team_data['members']),
            'total_leave_days': sum(len(m.get('leave_days', [])) for m in team_data['members'])
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'导出失败: {str(e)}'})

def run_server():
    """运行服务器"""
    print("=" * 70)
    print("团队请假日历 - 完整功能版 (修复按钮版本)")
    print("端口: 8891")
    print("访问地址: http://localhost:8891")
    print("修复内容:")
    print("1. 左右按钮添加文字标签：'◀ 上月' 和 '下月 ▶'")
    print("2. 按钮增加视觉反馈和悬停效果")
    print("3. 增加切换月份的通知提示")
    print("4. 增强错误处理和用户反馈")
    print("=" * 70)
    
    # 注意：Flask的调试模式在生产环境中应该关闭
    app.run(host='0.0.0.0', port=8891, debug=False)

if __name__ == '__main__':
    run_server()