# SESSION-20261203-113-CODEX

Một chat điều phối và triển khai. Phạm vi là kế hoạch khám phá theo trích dẫn và mốc đầu tiên của sản phẩm online. Model/effort thực tế chưa xác minh.

Đã viết kế hoạch bốn mốc, thêm trang /explore, API /public/references/{work_id}, CLI explore_references.py và test_reference_discovery.py. Hướng cạnh là bài nguồn trích dẫn bài đích. Một lần bấm mở một bước, tối đa 20 ID/trang. Tìm seed qua dịch vụ tìm kiếm OpenAlex hiện có. Mỗi cạnh có nguồn từ danh sách referenced_works; mã băm trang nguồn và trang metadata được trả cùng thời điểm lấy.

Kiểm chứng: chạy pytest tests/unit/test_reference_discovery.py tests/integration/test_public_routes.py tests/integration/test_ui.py -q -p no:cacheprovider với PYTHONPATH=src và basetemp riêng. 26 passed, 2 cảnh báo deprecation. Fixtures kiểm trùng, tự trỏ, sai ID, thiếu trường bắt buộc, rò nhãn, trang rỗng, metadata không phân giải, offset sai và CLI exit 1. Pilot đầu bị sandbox hạn chế mạng; khi có quyền, CLI đọc W2741809807 với 44 reference duy nhất và trả 20 mục ở trang đầu.

Browser Edge thật: lần đầu gặp “store not initialized”. Đã khởi tạo kho SQLite bằng lệnh init-storage chính thức với PYTHONPATH=src. Lần sau tìm theo tiêu đề nhận 10 bài, chọn W2741809807, mở được trang 1–20/44 và đi tiếp tới W1560783210, trang của bài con trả 1–20/44. Đây là kiểm tra vận hành cho một đường đi. Chất lượng xếp hạng mở rộng chưa đo.

Bước kỹ thuật tiếp: mốc 2 lưu snapshot phản hồi và cạnh nguyên tử, cache phía máy chủ và kiểm replay. Mốc 3 mới tự động mở rộng ứng viên, mốc 4 đánh giá. SG-033 vẫn là hạng mục kế tiếp trong bảng học thuật.
