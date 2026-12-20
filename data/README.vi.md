# Dữ liệu

> English version: [README.md](README.md)

Giai đoạn chung: 01/01/2015 – 31/12/2024 (3.653 ngày). Ngày thủy văn 07:00–07:00 giờ Việt Nam.

| Thư mục | Nội dung | Có trên kho công khai |
|---|---|---|
| `raw/earth_engine/` | IMERG V07 + ERA5-Land theo ngày (19 cột) | Có |
| `raw/mrc_portal/` | Mực nước Tân Châu tải thủ công từ MRC Data Portal (trạm VN_019803) | **Không** – giấy phép MRC |
| `intermediate/earth_engine/yearly_reconstructed/` | Tách theo năm từ bảng raw (xem README trong thư mục) | Có |
| `intermediate/gldas/` | 21 biến GLDAS-2.1, trung bình ngày theo lưu vực thượng nguồn | Có |
| `intermediate/glofas/` | Lưu lượng tái phân tích GloFAS tại 6 trạm thượng nguồn | Có |
| `intermediate/mrc/` | `TanChau_daily.csv`: mực nước trung bình ngày | **Không** |
| `merged/` | Bảng 28 biến (GLDAS + GloFAS + mực nước) | **Không** (có cột `H_TanChau`) |
| `final/` | Bảng 35 cột – đầu vào của `src/preprocessing/preprocess_features.py` | **Không** |
| `processed/` | `train_final.csv`, `valid_final.csv`, `test_final.csv` (sinh ra ở bước 1) | **Không** |
| `targets/` | Nhãn M1–M4 (sinh ra ở bước 2) | **Không** |
| `support/manifest/` | Danh sách URL GLDAS dùng để tải | Có |
| `support/spatial/` | Lưu vực thượng nguồn Tân Châu, HydroBASINS cấp 8 (GeoJSON) | Có |
| `descriptions/` | Mô tả biến (19 cột raw, 28 biến, 34 biến mô hình), từ điển đặc trưng | Có |

## Dựng lại phần dữ liệu MRC

Chuỗi mực nước Tân Châu là dữ liệu của MRC và không được phân phối lại (xem ghi chú giấy phép). Để dựng lại mọi thứ phụ thuộc vào nó:

1. **Xin dữ liệu.** Tải chuỗi mực nước Tân Châu (trạm VN_019803, mực nước đo thủ công, 2015–2024) từ https://portal.mrcmekong.org
   hoặc xin qua mrcdata@mrcmekong.org, và chấp nhận Giấy phép sử dụng dữ liệu phi thương mại của MRC. Giấy phép gắn với cá nhân nhận dữ liệu.
2. **Trung bình ngày.** Tính trung bình theo ngày thủy văn 07:00–07:00, lưu thành `intermediate/mrc/TanChau_daily.csv` (cột `date`, `H_TanChau`).
3. **Ghép bảng.** Chạy `src/data_collection/merge_and_validation/merge_final_28vars.py`, rồi `merge_extended_35cols.py`, và đổi tên các tệp
   `*_rebuilt.csv` về tên chuẩn (hoặc dùng `src/data_collection/gldas/merge_final.py` cho bảng 28 biến). Kết quả là
   `final/Mekong_TanChau_2015_2024_extended_35cols.csv`.
4. **Đặc trưng và chia tập.** `python src/preprocessing/preprocess_features.py` tạo `processed/{train,valid,test}_final.csv`.
5. **Nhãn.** `python src/training/make_targets.py` tạo `targets/M1_targets.csv` … `M4_targets.csv`.
6. **Mô hình (tùy chọn).** `train_m1.py` … `train_m4.py` và `summarize.py` huấn luyện lại và ghi đè `models/`, `results/`;
   `kiem_tra_model_da_luu.py` kiểm tra mô hình đã lưu mà không huấn luyện lại.

Bước 4 và 5 đã được chạy lại từ bảng cuối trong môi trường cố định phiên bản (`requirements.txt`, Python 3.12) và cho lại các tệp dùng trong bài
với sai khác không quá 1e-13. Checksum của gói dữ liệu gốc nằm trong `docs/data_provenance/CHECKSUMS_SHA256.txt`; kết quả kiểm tra nằm trong
`docs/data_provenance/reproducibility_check.csv`. Không có chuỗi MRC, phần phân tích trong `src/analysis` vẫn chạy được từ `data/derived/` và `data/mrc_derived/`.

## Còn thiếu

- Mã tải GloFAS 6 trạm và mã xử lý mực nước MRC thành trung bình ngày chưa có trong kho; hiện chỉ có kết quả trung gian.
- Mã Earth Engine là bản phục dựng, không khẳng định trùng từng byte với notebook gốc.

## Nguồn

- GloFAS-ERA5 v4 (Harrigan et al. 2020), Copernicus EMS – CC BY 4.0
- GLDAS Noah 2.1 3 giờ (Beaudoing & Rodell 2020), NASA GES DISC – cần tài khoản Earthdata
- GPM IMERG Final V07 (Huffman et al. 2023), NASA GES DISC
- ERA5-Land (Muñoz-Sabater et al. 2021), Copernicus C3S
- HydroBASINS (Lehner & Grill 2013)
- MRC Data Portal – giấy phép phi thương mại, không phân phối lại
