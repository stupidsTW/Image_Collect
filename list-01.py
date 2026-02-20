import os
import subprocess
import sys

def clear_screen():
    # 根據作業系統清除畫面 (Windows 用 'cls', Mac/Linux 用 'clear')
    os.system('cls' if os.name == 'nt' else 'clear')

def show_menu():
    scripts = {
        "1": ("collate-03-csv.py", "相片分時整理"),
        "2": ("collate-06-csv-time.py", "相片分時整理 (相機時差版)"),
        "3": ("folder-01.py", "新增序列資料夾 (所在位置)"),
        "4": ("folder-02.py", "新增序列資料夾 (指定位置)"),
        "5": ("rename-pair-01.py", "資料夾名稱批次變更")
    }

    while True:
        clear_screen()
        print("="*30)
        print("      相片與資料夾管理工具")
        print("="*30)
        for key, value in scripts.items():
            print(f"[{key}] {value[1]} ({value[0]})")
        print("[Q] 離開程式")
        print("-"*30)

        choice = input("請選擇要執行的功能: ").strip().upper()

        if choice == 'Q':
            print("程式已結束。")
            break
        
        if choice in scripts:
            script_name = scripts[choice][0]
            print(f"\n>>> 正在啟動: {scripts[choice][1]}...\n")
            
            try:
                # 執行子程序
                # 使用 sys.executable 確保使用與當前相同的 Python 解釋器
                subprocess.run([sys.executable, script_name])
            except Exception as e:
                print(f"執行時發生錯誤: {e}")
            
            input("\n執行完畢，按 Enter 鍵回到選單...")
        else:
            input("無效的選擇，按 Enter 鍵重新輸入...")

if __name__ == "__main__":
    show_menu()