import os

def create_numbered_folders():
    """
    允許使用者指定位置，並在該處建立編號資料夾（格式為三位數）。
    """
    # 1. 取得目標路徑
    while True:
        base_path = input("請輸入想要建立資料夾的目標路徑 (直接按 Enter 則使用當前目錄): ").strip()
        
        # 如果使用者直接按 Enter，就用程式當前執行的位置
        if not base_path:
            base_path = os.getcwd()
        
        # 檢查路徑是否存在，如果不存在則嘗試建立
        if not os.path.exists(base_path):
            try:
                os.makedirs(base_path, exist_ok=True)
                break
            except Exception as e:
                print(f"路徑無效且無法建立：{e}，請重新輸入。")
        else:
            break

    # 2. 取得起始數字
    while True:
        try:
            start_str = input("請輸入起始編號: ")
            start = int(start_str)
            break
        except ValueError:
            print("輸入錯誤：請輸入整數。")

    # 3. 取得結束數字
    while True:
        try:
            end_str = input("請輸入結束編號: ")
            end = int(end_str)
            if end < start:
                print("結束編號不能小於起始編號，請重新輸入。")
            else:
                break
        except ValueError:
            print("輸入錯誤：請輸入整數。")

    print(f"\n正在路徑 '{base_path}' 下建立編號 {start} 到 {end} 的資料夾...")

    # 4. 執行建立動作
    for i in range(start, end + 1):
        folder_name = f"{i:03d}" 
        # 將目標路徑與資料夾名稱結合
        full_path = os.path.join(base_path, folder_name)
        
        try:
            os.makedirs(full_path, exist_ok=True)
            print(f"成功建立: {full_path}")
        except OSError as e:
            print(f"建立失敗 '{folder_name}': {e}")

if __name__ == "__main__":
    create_numbered_folders()