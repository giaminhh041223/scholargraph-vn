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
