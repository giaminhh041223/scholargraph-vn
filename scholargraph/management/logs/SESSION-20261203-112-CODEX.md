# SESSION-20261203-112-CODEX

Một chat kiêm điều phối và thực hiện. Phạm vi gồm chuẩn bị SG-030/033, nghiệm thu EXT-10, kiểm tra backend, frontend và phát hành mã nguồn. Model/effort thực tế chưa xác minh.

## Backend

API tìm bài trước đây thay top_k bằng 100 trước khi kiểm tra tham số nếu có lọc tiêu đề. Đã áp dụng cùng ràng buộc 1–100 cho đầu vào lọc, kiểm thử HTTP 400 với -1, 0 và 101. Bộ lọc hợp lệ trả đúng hai bài theo yêu cầu. Trang chủ đọc số tài liệu từ manifest SciFact, báo HTTP 500 khi manifest thiếu hoặc sai. Lần mở Edge đầu tiên timeout 90 s khi trang chủ khởi tạo mô hình trong lúc suite chạy.

## Frontend và khảo sát

Semantic Scholar cho phép thu hẹp và sắp xếp tập kết quả; PubMed hỗ trợ giới hạn theo trường tìm kiếm. Với bộ SciFact cục bộ, nhóm có sẵn API lọc tiêu đề trong 100 ứng viên đầu. Giao diện mới đưa bộ lọc lên form, ghi phạm vi cạnh ô nhập, thêm nhãn cho phương pháp và số kết quả, liên kết sang đồ thị, và chỉ hiển thị phản hồi của truy vấn hiện hành. [Semantic Scholar](https://webflow.semanticscholar.org/product/tutorials) · [PubMed](https://pubmed.ncbi.nlm.nih.gov/help/).

Edge headless qua Playwright và Uvicorn cục bộ: tìm diabetes, lọc diabet, nhận hai thẻ phù hợp; mở chi tiết và năm bài liên quan; chiều rộng 375 px không tràn ngang; lọc cụm không khớp cho trạng thái rỗng và đóng chi tiết cũ. Trang public và đồ thị mở được. Không có ngoại lệ JavaScript trong luồng thử. Kiểm tra giao diện desktop ở 1280 px. Trình duyệt yêu cầu favicon mặc định và máy chủ trả 404 cho tài nguyên này.

## Đánh giá và phát hành

- SG-030: tính trực tiếp bảng so sánh theo từng ca trong 24 packets, thêm vào docs/ERROR_ANALYSIS.md. Hai thành viên vẫn cần đọc và ghi nhận xét chung.
- SG-033: tạo phiếu tra cứu A cục bộ trong thư mục intake, gồm sáu truy vấn/tiêu đề ứng với sáu dòng cần ghi lý do. Người dùng xác nhận đồng đội là người chấm. Mốc thời gian chấm/xem test vẫn chưa được xác nhận. SG-034 chờ phân xử dev và duyệt cấu hình.
- EXT-10: 322 test lịch sử và pilot R4 đã có review độc lập PASS ở commit 1cee352. Đối chiếu bằng chứng và cập nhật trạng thái. Phiên này chạy lại verifier Public Search với PYTHONPATH=src: PASS, 156 hash trong manifest_hashes. verify_release.py kiểm 33 tệp freeze, verify_claims.py kiểm 8 claims và 9 số chính; Track C chưa đo.
- Git đích là origin/main của scholargraph-vn. Raw labels, thư mục chấm độc lập, hồ sơ có mã sinh viên và bộ trọng số nằm ngoài gói phát hành mã nguồn. SG-042–045 còn phụ thuộc vào nghiệm thu học thuật và công việc của nhóm.

## Kiểm chứng kết phiên

- Lượt toàn suite bắt đầu trước các chỉnh sửa cuối: 1615 passed, 2 cảnh báo deprecation Starlette/httpx/AnyIO, 1019.35 s. Lượt kiểm tập trung sau chỉnh sửa trên test_reproduction_audit, test_ui tích hợp, test_public_routes và test_manage_vn_labels: 31 passed trong 40.01 s. Hai lượt có ca trùng nhau.
- Chế độ --require-both-tracks ở CLI tái lập kiểm tra đủ kết quả văn bản và đồ thị cho bước nghiệm thu SG-042. Đây là kiểm thử công cụ. Hai thành viên còn phải ghi nhận lần chạy tái lập thật và diễn tập.
- Bản browser_smoke.cjs trong commit chạy PASS qua Edge thật. Xuất mã, UI, cấu hình và hai manifest từ Git sang thư mục tạm, dùng venv dự án, kiểm tra ba trang cùng ba tài nguyên đều HTTP 200. Kiểm tra này không tải lại bộ trọng số trên máy mới.
- verify_release.py PASS trên commit 544a0ce (33 tệp). verify_claims.py PASS sau chỉnh bản thảo báo cáo và slides. check_project.ps1 PASS: 53 task, 620 liên kết và 84 phiên.
- Đã push fast-forward commit sản phẩm 544a0ce5cba8dbd6a71e56a3112bd2863e6579f0 lên GitHub main. Đã đọc lại ref remote khớp commit. Đích phát hành là kho GitHub, ứng dụng chạy bằng Uvicorn theo README.
