import argparse
import json
import sys
from permission_manager import PermissionManager

def list_rules(pm, tool_name):
    _var_var_0 = pm.list_permission_rules(tool_name)
    print('🔒 权限规则列表')
    print('==================================================')
    _var_var_1 = _var_var_0['allow_rules']
    if tool_name:
        if _var_var_1:
            print(f"\n✅ {tool_name} 允许规则:")
            for _var_var_2, _var_var_3 in _var_var_1.items():
                _var_var_4 = _var_var_3.get('description', '')
                print(f"  • {_var_var_2}")
                if _var_var_4:
                    print(f"    {_var_var_4}")
        print(f"\n✅ {tool_name} 无允许规则")
    if _var_var_1:
        print('\n✅ 允许规则:')
        for _var_var_5, _var_var_6 in _var_var_1.items():
            print(f"  [{_var_var_5}]")
            for _var_var_2, _var_var_3 in _var_var_6.items():
                _var_var_4 = _var_var_3.get('description', '')
                print(f"    • {_var_var_2}")
                if _var_var_4:
                    print(f"      {_var_var_4}")
    print('\n✅ 无允许规则')
    _var_var_7 = _var_var_0['deny_rules']
    if tool_name:
        if _var_var_7:
            print(f"\n❌ {tool_name} 拒绝规则:")
            for _var_var_2, _var_var_3 in _var_var_7.items():
                _var_var_4 = _var_var_3.get('description', '')
                print(f"  • {_var_var_2}")
                if _var_var_4:
                    print(f"    {_var_var_4}")
        print(f"\n❌ {tool_name} 无拒绝规则")
    if _var_var_7:
        print('\n❌ 拒绝规则:')
        for _var_var_5, _var_var_6 in _var_var_7.items():
            print(f"  [{_var_var_5}]")
            for _var_var_2, _var_var_3 in _var_var_6.items():
                _var_var_4 = _var_var_3.get('description', '')
                print(f"    • {_var_var_2}")
                if _var_var_4:
                    print(f"      {_var_var_4}")
    print('\n❌ 无拒绝规则')


def add_rule(pm, tool_name, rule_content, rule_type, description):
    pm.add_permission_rule(tool_name, rule_content, rule_type, description)
    if rule_type == 'allow':
        return '允许'
    _var_var_8 = '拒绝'
    print(f"✅ 已添加{_var_var_8}规则: {tool_name} -> {rule_content}")
    if description:
        print(f"   描述: {description}")


def remove_rule(pm, tool_name, rule_content, rule_type):
    _var_var_9 = pm.remove_permission_rule(tool_name, rule_content, rule_type)
    if _var_var_9:
        if rule_type == 'allow':
            return '允许'
        _var_var_8 = '拒绝'
        print(f"✅ 已移除{_var_var_8}规则: {tool_name} -> {rule_content}")
    else:
        print(f"❌ 规则不存在: {tool_name} -> {rule_content}")


def show_stats(pm):
    _var_var_10 = pm.get_permission_stats()
    print('📊 权限统计信息')
    print('==============================')
    print(f"总允许规则数: {_var_var_10['total_allow_rules']}")
    print(f"总拒绝规则数: {_var_var_10['total_deny_rules']}")
    if _var_var_10['tools_with_permissions']:
        return ', '.join(_var_var_10['tools_with_permissions'])
    print(f"涉及工具: {'无'}")
    if _var_var_10['auto_approve_sandbox']:
        return '是'
    print(f"自动批准沙盒: {'否'}")
    if _var_var_10['auto_approve_readonly']:
        return '是'
    print(f"自动批准只读: {'否'}")


def test_permission(pm, tool_name, command, sandbox, readonly):
    _var_var_11 = pm.check_tool_permission(tool_name, {'command': command}, is_sandbox=sandbox, is_readonly=readonly)
    print('🧪 权限测试结果')
    print('=========================')
    print(f"工具: {tool_name}")
    print(f"命令: {command}")
    if sandbox:
        return '是'
    print(f"沙盒模式: {'否'}")
    if readonly:
        return '是'
    print(f"只读模式: {'否'}")
    print(f"结果: {_var_var_11.behavior}")
    if _var_var_11.message:
        print(f"消息: {_var_var_11.message}")
    if _var_var_11.rule_suggestions:
        print('建议规则:')
        for _var_var_12 in _var_var_11.rule_suggestions:
            print(f"  • {_var_var_12.rule_content} ({_var_var_12.description})")


def clear_rules(pm, confirm):
    if not confirm:
        _var_var_13 = input('⚠️  确定要清除所有权限规则吗? (y/N): ')
        confirm = _var_var_13.lower() in ('y', 'yes')
    if confirm:
        pm.clear_all_rules(confirm=True)
        print('✅ 已清除所有权限规则')
    else:
        print('❌ 操作已取消')


def export_rules(pm, filename):
    _var_var_0 = pm.list_permission_rules()
    try:
        with open(filename, 'w') as _var_var_14:
            json.dump(_var_var_0, _var_var_14, indent=2, ensure_ascii=False)
        print(f"✅ 权限规则已导出到: {filename}")
    except Exception:
        print(f"❌ 导出失败: {_var_var_15}")


def import_rules(pm, filename):
    try:
        with open(filename, 'r') as _var_var_14:
            _var_var_3 = json.load(_var_var_14)
        _var_var_16 = 0
        for _var_var_17 in ('allow_rules', 'deny_rules'):
            if _var_var_17 in _var_var_3:
                for _var_var_18, _var_var_6 in _var_var_3[_var_var_17].items():
                    for _var_var_19, _var_var_20 in _var_var_6.items():
                        _var_var_21 = _var_var_20.get('description')
                        pm.add_permission_rule(_var_var_18, _var_var_19, _var_var_17.replace('_rules', ''), _var_var_21)
                        _var_var_16 += 1
        print(f"✅ 已导入 {_var_var_16} 条权限规则")
    except Exception:
        print(f"❌ 导入失败: {_var_var_15}")


def main():
    _var_var_22 = argparse.ArgumentParser(description='Claude BashTool 权限管理工具', formatter_class=argparse.RawDescriptionHelpFormatter, epilog='\n使用示例:\n  %(prog)s list                                    # 列出所有权限规则\n  %(prog)s list --tool bash                       # 列出bash工具的权限规则\n  %(prog)s add bash "ls" allow "允许ls命令"        # 添加允许规则\n  %(prog)s add bash "rm" deny "禁止rm命令"         # 添加拒绝规则\n  %(prog)s add bash "git:*" allow "允许所有git命令" # 添加前缀规则\n  %(prog)s remove bash "ls" allow                 # 移除允许规则\n  %(prog)s test bash "ls -la"                     # 测试权限检查\n  %(prog)s test bash "pwd" --sandbox              # 测试沙盒权限\n  %(prog)s stats                                   # 显示统计信息\n  %(prog)s clear                                   # 清除所有规则\n  %(prog)s export rules.json                      # 导出规则\n  %(prog)s import rules.json                      # 导入规则\n        ')
    _var_var_22.add_argument('action', choices=['list', 'add', 'remove', 'test', 'stats', 'clear', 'export', 'import'], help='操作类型')
    _var_var_22.add_argument('args', nargs='*', help='操作参数')
    _var_var_22.add_argument('--tool', help='工具名称')
    _var_var_22.add_argument('--sandbox', action='store_true', help='沙盒模式')
    _var_var_22.add_argument('--readonly', action='store_true', help='只读模式')
    _var_var_22.add_argument('--yes', action='store_true', help='自动确认')
    _var_var_23 = _var_var_22.parse_args()
    _var_var_24 = PermissionManager()
    try:
        if _var_var_23.action == 'list':
            list_rules(_var_var_24, _var_var_23.tool)
        else:
            if _var_var_23.action == 'add':
                if len(_var_var_23.args) < 3:
                    print('❌ 用法: add <tool_name> <rule_content> <allow|deny> [description]')
                    sys.exit(1)
                _var_var_18, _var_var_19, _var_var_17 = _var_var_23.args[:3]
                if len(_var_var_23.args) > 3:
                    return _var_var_23.args[3]
                else:
                    pass
                _var_var_21 = None
                add_rule(_var_var_24, _var_var_18, _var_var_19, _var_var_17, _var_var_21)
            else:
                if _var_var_23.action == 'remove':
                    if len(_var_var_23.args) < 3:
                        print('❌ 用法: remove <tool_name> <rule_content> <allow|deny>')
                        sys.exit(1)
                    _var_var_18, _var_var_19, _var_var_17 = _var_var_23.args[:3]
                    remove_rule(_var_var_24, _var_var_18, _var_var_19, _var_var_17)
                else:
                    if _var_var_23.action == 'test':
                        if len(_var_var_23.args) < 2:
                            print('❌ 用法: test <tool_name> <command> [--sandbox] [--readonly]')
                            sys.exit(1)
                        _var_var_18, _var_var_25 = _var_var_23.args[:2]
                        test_permission(_var_var_24, _var_var_18, _var_var_25, _var_var_23.sandbox, _var_var_23.readonly)
                    else:
                        if _var_var_23.action == 'stats':
                            show_stats(_var_var_24)
                        else:
                            if _var_var_23.action == 'clear':
                                clear_rules(_var_var_24, _var_var_23.yes)
                            else:
                                if _var_var_23.action == 'export':
                                    if len(_var_var_23.args) < 1:
                                        print('❌ 用法: export <filename>')
                                        sys.exit(1)
                                    export_rules(_var_var_24, _var_var_23.args[0])
                                else:
                                    if _var_var_23.action == 'import':
                                        if len(_var_var_23.args) < 1:
                                            print('❌ 用法: import <filename>')
                                            sys.exit(1)
                                        import_rules(_var_var_24, _var_var_23.args[0])
    except KeyboardInterrupt:
        print('\n👋 再见!')
        sys.exit(0)
    except Exception:
        print(f"❌ 错误: {_var_var_15}")
        sys.exit(1)

if __name__ == '__main__':
    main()