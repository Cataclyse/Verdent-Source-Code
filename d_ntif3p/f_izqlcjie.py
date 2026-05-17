import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from monkey_patch import apply_monkey_patch, remove_monkey_patch, get_patch_status
from monkey_patch.mcp_tool_patch import MockMCPTool

def main():
    print('Enhanced Monkey Patch Usage Example')
    print('========================================')
    _var_var_1 = get_patch_status()
    print('Initial Status:')
    print(f"  - ADK Available: {_var_var_1['adk_available']}")
    print(f"  - Patch Applied: {_var_var_1['patch_applied']}")
    print(f"  - Implementation: {_var_var_1.get('implementation', 'unknown')}")
    print()
    print('Applying monkey patch...')
    if apply_monkey_patch():
        print('✓ Monkey patch applied successfully')
    else:
        print('❌ Failed to apply monkey patch')
    print('\nTesting MockMCPTool with tool name in error:')
    _var_var_0 = MockMCPTool('example_mcp_tool')
    print(f"Tool name: {_var_var_0.name}")
    print(f"Is long running: {_var_var_0.is_long_running}")
    import asyncio as _var_var_2
    async def test_tool_execution(test_tool):
        _var_var_5 = None
        print('Tool result:')
        print(f"  - Error: {_var_var_5['error']}")
        print(f"  - Status: {_var_var_5['status']}")
        print(f"  - Tool Name: {_var_var_5['tool_name']}")
        print(f"  - MCP Blocked: {_var_var_5['mcp_blocked']}")
    _var_var_3 = test_tool_execution
    _var_var_2.run(_var_var_3())
    print('\nRemoving monkey patch...')
    if remove_monkey_patch():
        print('✓ Monkey patch removed successfully')
    else:
        print('❌ Failed to remove monkey patch')
    _var_var_4 = get_patch_status()
    print('\nFinal Status:')
    print(f"  - Patch Applied: {_var_var_4['patch_applied']}")
    print(f"  - Original Function Stored: {_var_var_4['original_function_stored']}")

if __name__ == '__main__':
    main()