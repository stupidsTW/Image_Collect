import os

def create_folders_from_list():
    """根據使用者輸入的清單，批次建立資料夾。"""

    # 1. 輸入目標資料夾路徑
    target_dir = input("請輸入要建立子資料夾的目標路徑：")
    if not os.path.isdir(target_dir):
        print("錯誤：你輸入的路徑不存在。")
        return

    # 2. 輸入包含資料夾名稱的txt檔案路徑
    txt_file_path = input("請輸入包含資料夾名稱的 .txt 檔案路徑：")
    if not os.path.isfile(txt_file_path):
        print("錯誤：你輸入的 .txt 檔案不存在。")
        return

    # 讀取 .txt 檔案中的所有資料夾名稱
    try:
        with open(txt_file_path, 'r', encoding='utf-8') as f:
            folder_names = [line.strip() for line in f if line.strip()]
    except Exception as e:
        print(f"讀取檔案時出錯：{e}")
        return

    if not folder_names:
        print("警告：.txt 檔案中沒有可用的資料夾名稱。")
        return

    print("---")
    print("以下是所有可選擇的資料夾名稱：")

    # 顯示所有資料夾名稱
    for i, name in enumerate(folder_names):
        print(f"{i+1}. {name}")

    print("---")
    print("請輸入要建立的資料夾序號，以空格隔開，例如：1 3 5。")
    print("如果你想建立所有資料夾，請輸入 'all'。輸入 'end' 結束。")

    while True:
        choice = input("\n你的選擇：")

        if choice.lower() == 'end':
            print("程式已終止。")
            return

        selected_indices = []
        if choice.lower() == 'all':
            selected_indices = range(len(folder_names))
        else:
            try:
                # 處理使用者輸入的多個序號
                selected_indices = [int(i) - 1 for i in choice.split()]
            except ValueError:
                print("無效的輸入，請確認你輸入的是數字或 'all'。")
                continue

        created_count = 0
        failed_count = 0
        
        for index in selected_indices:
            if 0 <= index < len(folder_names):
                selected_name = folder_names[index]
                folder_path = os.path.join(target_dir, selected_name)
                
                # 4. 建立資料夾
                try:
                    os.makedirs(folder_path)
                    print(f"✅ 成功建立資料夾：{folder_path}")
                    created_count += 1
                except FileExistsError:
                    print(f"⚠️ 資料夾已存在，跳過：{folder_path}")
                except OSError as e:
                    print(f"❌ 建立資料夾失敗 '{selected_name}'：{e}")
                    failed_count += 1
            else:
                print(f"無效的序號，已跳過：{index + 1}")

        print(f"\n總結：成功建立 {created_count} 個，失敗 {failed_count} 個。")

        # 提示使用者是否繼續
        cont = input("是否繼續？(y/n)")
        if cont.lower() != 'y':
            break

# 執行腳本
if __name__ == "__main__":
    create_folders_from_list()