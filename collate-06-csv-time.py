import os
import shutil
import re
from datetime import datetime, timedelta
from PIL import Image
from PIL.ExifTags import TAGS
import csv

# ── 這裡是你的固定相機時差設定區 ───────────────────────────────
# 請根據你的實際相機修改這部分（Make + Model 的組合最準確）
# 可以用下面註解裡的偵測方式先跑一次，找出你相機的實際字串
CAMERA_TIME_OFFSETS = {
    # 格式範例：
    "NIKON CORPORATION NIKON Z 30":          +1,
    "OPPO OPPO Reno6 Z 5G":      0,
    #"Sony ILCE-7M4":      8,     # α7 IV 忘了設時區，晚 8 小時
    #"Sony ILCE-1":        8,
    #"Apple iPhone 14 Pro": 0,
    #"DJI FC330":          8,     # 例如某些無人機
    # 找不到匹配時使用的預設時差（小時）
    "DEFAULT":             0
}
# ────────────────────────────────────────────────────────────────


def get_camera_make_model(image_path):
    """嘗試讀取相機 Make + Model，回傳組合字串或 None"""
    try:
        with Image.open(image_path) as img:
            exif_data = img.getexif()
            if not exif_data:
                return None
            
            # 使用 get() 方法直接取得字串值
            make = exif_data.get(271, "")
            model = exif_data.get(272, "")
            
            # 處理可能的 bytes 類型
            if isinstance(make, bytes):
                make = make.decode('utf-8', errors='ignore')
            if isinstance(model, bytes):
                model = model.decode('utf-8', errors='ignore')
            
            # 清理字串
            make = str(make).strip()
            model = str(model).strip()
            
            if make or model:
                camera_id = f"{make} {model}".strip()
                return camera_id
            return None
    except Exception as e:
        return None


def parse_time_from_filename(filename):
    """從檔名解析時間（如 IMG20260118142712.jpg）"""
    # 匹配常見的手機照片檔名格式
    patterns = [
        r'IMG(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})(\d{2})',  # IMG20260118142712
        r'(\d{4})(\d{2})(\d{2})_(\d{2})(\d{2})(\d{2})',    # 20260118_142712
        r'(\d{4})-(\d{2})-(\d{2})_(\d{2})-(\d{2})-(\d{2})', # 2026-01-18_14-27-12
    ]
    
    for pattern in patterns:
        match = re.search(pattern, filename)
        if match:
            try:
                groups = match.groups()
                year, month, day = int(groups[0]), int(groups[1]), int(groups[2])
                hour, minute, second = int(groups[3]), int(groups[4]), int(groups[5])
                return datetime(year, month, day, hour, minute, second)
            except:
                continue
    return None


def get_image_capture_time(image_path):
    """
    讀取照片拍攝時間，依序嘗試：
    1. DateTimeOriginal (36867) - 原始拍攝時間
    2. DateTimeDigitized (36868) - 數位化時間
    3. DateTime (306) - 修改時間
    4. 從檔名解析
    並根據相機型號自動加上對應的時差
    """
    filename = os.path.basename(image_path)
    dt = None
    time_source = None
    
    try:
        with Image.open(image_path) as img:
            exif_data = img.getexif()
            
            if exif_data:
                # 依序嘗試三個時間欄位
                time_tags = [
                    (36867, "DateTimeOriginal"),
                    (36868, "DateTimeDigitized"),
                    (306, "DateTime")
                ]
                
                for tag_id, tag_name in time_tags:
                    date_str = exif_data.get(tag_id)
                    if date_str:
                        try:
                            # 處理可能的 bytes 類型
                            if isinstance(date_str, bytes):
                                date_str = date_str.decode('utf-8', errors='ignore')
                            
                            dt = datetime.strptime(str(date_str), '%Y:%m:%d %H:%M:%S')
                            time_source = tag_name
                            break
                        except:
                            continue
    except Exception as e:
        pass
    
    # 如果 EXIF 沒有時間資訊，嘗試從檔名解析
    if dt is None:
        dt = parse_time_from_filename(filename)
        if dt:
            time_source = "檔名"
    
    # 還是沒有時間資訊
    if dt is None:
        return None, None
    
    # 取得相機識別字串並應用時差
    camera_id = get_camera_make_model(image_path)
    
    # 決定時差
    if camera_id and camera_id in CAMERA_TIME_OFFSETS:
        offset_hours = CAMERA_TIME_OFFSETS[camera_id]
    else:
        offset_hours = CAMERA_TIME_OFFSETS["DEFAULT"]
    
    adjusted_time = dt + timedelta(hours=offset_hours)
    
    return adjusted_time, {
        'source': time_source,
        'original': dt,
        'offset': offset_hours,
        'camera': camera_id
    }


def organize_images_by_time(source_folder, time_range_minutes, group_name="groups"):
    if not os.path.isdir(source_folder):
        print(f"錯誤：來源資料夾 '{source_folder}' 不存在。")
        return []

    time_delta = timedelta(minutes=time_range_minutes)
    image_groups = []
    grouped_folder_info = []

    # 收集所有支援的圖片
    image_files = []
    skipped_files = []
    
    print("\n開始掃描圖片...")
    for filename in os.listdir(source_folder):
        filepath = os.path.join(source_folder, filename)
        if not os.path.isfile(filepath):
            continue
        if not filename.lower().endswith(('.jpg', '.jpeg', '.png', '.tiff', '.tif')):
            continue

        print(f"\n處理：{filename}")
        capture_time, info = get_image_capture_time(filepath)
        
        if capture_time is not None:
            image_files.append((filepath, capture_time))
            
            # 顯示詳細資訊
            print(f"  ✓ 時間來源：{info['source']}")
            if info['camera']:
                print(f"  📷 相機：{info['camera']}")
            print(f"  🕐 原始時間：{info['original'].strftime('%Y-%m-%d %H:%M:%S')}")
            if info['offset'] != 0:
                print(f"  ⚙️  時差調整：{info['offset']:+d} 小時")
            print(f"  ✓ 校正後：{capture_time.strftime('%Y-%m-%d %H:%M:%S')}")
        else:
            print(f"  ✗ 跳過：無法取得時間資訊")
            skipped_files.append(filename)

    if skipped_files:
        print(f"\n⚠️  共有 {len(skipped_files)} 個檔案無法取得時間：")
        for f in skipped_files[:5]:  # 只顯示前5個
            print(f"  • {f}")
        if len(skipped_files) > 5:
            print(f"  ... 還有 {len(skipped_files) - 5} 個")

    if not image_files:
        print("\n沒有找到任何帶有拍攝時間的圖片。")
        return []

    print(f"\n✓ 成功讀取 {len(image_files)} 張照片的時間資訊")

    # 按時間排序
    valid_images = sorted(image_files, key=lambda x: x[1])

    # 分群
    current_group = []
    for filepath, capture_time in valid_images:
        if not current_group:
            current_group = [(filepath, capture_time)]
        else:
            if capture_time - current_group[0][1] <= time_delta:
                current_group.append((filepath, capture_time))
            else:
                image_groups.append(current_group)
                current_group = [(filepath, capture_time)]

    if current_group:
        image_groups.append(current_group)

    # 每天序號
    daily_sequence = {}

    print("\n" + "="*60)
    print("開始建立群組資料夾...")
    print("="*60)

    for group in image_groups:
        first_time = group[0][1]
        date_key = first_time.strftime('%Y%m%d')
        time_str = first_time.strftime('%H%M%S')

        daily_sequence[date_key] = daily_sequence.get(date_key, 0) + 1
        sn = f"{daily_sequence[date_key]:02d}"

        folder_name = f"{date_key}-{sn}-{time_str}-{group_name}"
        dest_folder = os.path.join(source_folder, folder_name)

        os.makedirs(dest_folder, exist_ok=True)
        print(f"\n📁 建立資料夾：{folder_name}")
        print(f"  ⏰ 時間範圍：{group[0][1].strftime('%H:%M:%S')} ~ {group[-1][1].strftime('%H:%M:%S')}")
        print(f"  📸 共 {len(group)} 張照片")

        for fp, _ in group:
            try:
                shutil.move(fp, dest_folder)
                print(f"    ✓ {os.path.basename(fp)}")
            except Exception as e:
                print(f"    ✗ 移動失敗 {os.path.basename(fp)}: {e}")

        grouped_folder_info.append((folder_name, date_key, sn))

    print("\n" + "="*60)
    print("整理完成！")
    print("="*60)
    return grouped_folder_info


def export_to_csv(data, output_path):
    if not data:
        return
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['資料夾名稱', '日期', '序號'])
        writer.writerows(data)
    print(f"\n✓ 已匯出摘要：{output_path}")


if __name__ == "__main__":
    print("=" * 60)
    print("照片按時間分群整理工具（支援多種時間來源）")
    print("=" * 60)

    source_folder = input("\n請輸入來源資料夾完整路徑：").strip()
    if not os.path.isdir(source_folder):
        print("資料夾不存在，結束程式。")
        exit()

    try:
        minutes = float(input("群組時間範圍（分鐘，例如 5 或 10）："))
        if minutes <= 0:
            raise ValueError
    except:
        print("輸入無效，使用預設 5 分鐘")
        minutes = 5

    suffix = input("群組資料夾後綴（預設：groups）：").strip()
    if not suffix:
        suffix = "groups"

    print(f"\n📋 設定說明：")
    print("• 依序嘗試：DateTimeOriginal → DateTimeDigitized → DateTime → 檔名")
    print("• 使用固定相機時差對應表（可在程式上方修改）")
    print("• 找不到對應相機時，將使用 DEFAULT 的時差")
    print("-" * 60)

    grouped_data = organize_images_by_time(source_folder, minutes, suffix)

    if grouped_data:
        csv_path = os.path.join(source_folder, "grouped_folders_summary.csv")
        export_to_csv(grouped_data, csv_path)
    else:
        print("沒有產生任何群組。")