# Demo giai đoạn B

Crossref đã nghiệm thu. Crawler JOSS đã có pilot R4 PASS và 322 regression tests PASS, [review độc lập R4 đạt PASS](../../management/public_search/reviews/SOL/EXT10-107-R4.md).

## Tra metadata DOI

Từ PowerShell tại `D:/Web_mining_20261/scholargraph`:

```powershell
.venv/Scripts/python.exe scripts/enrich_public.py --project-root . --doi 10.21105/joss.03021 --output-dir data/public_search/phase_b/crossref-demo-moi
```

Chọn output mới cho mỗi lần gọi. `result.json` giữ metadata, provenance và lỗi; `raw.json` giữ response đã nhận, kể cả body lỗi HTTP không phải JSON. `status=success` tương ứng exit 0; lỗi tương ứng exit 1. Lần gọi thật có thể lỗi mạng/quota hoặc dữ liệu nguồn thay đổi.

[Pilot đã lưu](../../artifacts/reports/public_search/phase_b/crossref-live-history-107.json): 5 lượt gọi, 3 thành công và 2 HTTP 404. Bản ghi OpenAlex gốc không đổi; xung đột abstract/citation count lưu riêng. Không đọc sidecar như một bản cập nhật library.

## Quét JOSS

Lệnh dưới đây chạy một run mới; kết quả phụ thuộc dữ liệu nguồn tại thời điểm chạy:

```powershell
.venv/Scripts/python.exe scripts/crawl_public.py --project-root . --config configs/public_site_joss.json --run-dir data/public_search/joss/demo-moi
.venv/Scripts/python.exe scripts/crawl_public.py --project-root . --config configs/public_site_joss.json --run-dir data/public_search/joss/demo-moi --resume --query archaeological
```

Crawler lấy metadata từ trang danh sách bài đã xuất bản và tối đa 3 bài theo cấu hình hiện tại. Query lọc cục bộ trên các bài đã thu thập, không tìm toàn bộ JOSS. Resume kiểm raw/checkpoint và robots mới; lỗi thiếu/hỏng dữ liệu phải FAIL, không bỏ qua.

[Pilot R4 đã chạy](../../artifacts/reports/public_search/phase_b/joss-live-r4-107.json): new run, resume và query đều exit 0; 4 trang HTML = 1 listing + 3 bài, 40 liên kết = 20 liên kết duy nhất + 20 lần lặp. Trong 20 bài được phát hiện chỉ thu 3 bài theo cap, còn 17 chưa quét. Tổng audit sau hai resume có 7 HTTP success (4 HTML + 3 robots). Thời gian CLI gồm startup/network: new 13.632s, resume 3.079s, query 1.806s; đây là 3 phép đo riêng, không phải percentile.

| DOI | Bài đã thu thập |
|---|---|
| [10.21105/joss.08883](https://joss.theoj.org/papers/10.21105/joss.08883) | HySoP: Hybrid Simulation with Particles |
| [10.21105/joss.09260](https://joss.theoj.org/papers/10.21105/joss.09260) | eratosthenes: Synchronizing archaeological chronologies with a focus on artifact types |
| [10.21105/joss.09644](https://joss.theoj.org/papers/10.21105/joss.09644) | Newtrinos.jl: A Julia Package for Global Analysis of Neutrino Data |

Có thể xem [records JSON đã lưu](../../data/public_search/joss/runs/live-r4-107/records.json). Cấu hình cách nhau tối thiểu 3 giây đã được kiểm bằng test đồng hồ; chưa đo timestamp bắt đầu từng request live. Không suy interval từ thời gian hoàn tất response. [Pilot R3 FAIL](../../artifacts/reports/public_search/phase_b/joss-live-r3-107.json) do parser nhầm `aria-label` vẫn giữ nguyên; R4 là run mới trên code đã sửa.

Có thể lấy DOI trong `records.json` rồi dùng `enrich_public.py --doi DOI`. Không truyền `JossPaperRecord` vào `--record-json`, vì tham số này yêu cầu `PaperRecord` v1 đầy đủ. DOI JOSS09260 có trang HTML hợp lệ nhưng Crossref pilot trả 404; không coi hai nguồn luôn có cùng độ phủ.

Crossref/JOSS dùng CLI riêng; giao diện `/public/ui` vẫn tìm OpenAlex/arXiv. Không tải PDF, không quét ngoài host, không có lịch chạy tự động.
