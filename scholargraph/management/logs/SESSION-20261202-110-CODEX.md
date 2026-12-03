# SESSION-20261202-110-CODEX

SG-033. Đối chiếu nhãn dev, kiểm tra CLI và sửa hướng dẫn nhận nhãn. Một chat kiêm điều phối và thực hiện.

## Bằng chứng đầu vào

- Đọc JSONL và so SHA-256 hai tệp ở gốc với bản trong data/annotations/v1_dev_labels_raw. A = 099ea1c5dcb8de59025bf95244b1845c9810f2fcb4c5aad206685605e8dda998, B = 7d3e997b6169820d29a6b855c46eb1adb456d6a5c8c1fc275be8400001ad8660.
- Khóa (query_id, doc_id) của A và B đều khớp chính xác 219 cặp dev v1, giao với 227 khóa dev v2 bằng 0. A có 213 nhãn 0, 2 nhãn 1, 3 unjudged thiếu lý do và 1 null (vn:dev:009 / openalex:W4403990196). B có 214 nhãn 0, 4 nhãn 1, 1 nhãn 2. Hai người trùng 210/215 cặp cùng có nhãn số trên v1.
- Các mẫu dev trong cả ba ZIP kit tại artifacts đều trống. Hai tệp kết quả v2 trong thư mục thử nghiệm có annotator machine_A và machine_B. Chưa có đầu vào để đo đồng thuận của hai người trên v2.
- SG-030 còn joint note (pending) và duyệt của owner. Tệp error_packets.json có 24 phần tử. SG-034 chưa có configs/frozen_vn.json. Board core: DONE 42, REVIEW 1, IN_PROGRESS 1, TODO 5, DEFERRED 4. Nhánh phụ EXT-10 có review kỹ thuật R4 PASS trong management/public_search/reviews/SOL/EXT10-107-R4.md; state riêng còn ở trước thời điểm review.

## Công việc và kiểm chứng

Đã bổ sung đối chiếu chính xác tập cặp với pool/split cho CLI merge, phát hiện unjudged thiếu lý do và cặp phân xử ngoài hai tệp nguồn. Đã sửa lệnh trong docs/SUBMISSION_CHECKLIST.md và hướng dẫn giữ agreement dev/test riêng. Kiểm trực tiếp hai tệp gốc bằng merge với pool v2 và --split dev: exit 1 tại dòng 49 của A, không sinh tệp gộp.

Chạy pytest tests/unit/test_manage_vn_labels.py tests/unit/test_vn_eval.py tests/unit/test_vn_pool.py -q -p no:cacheprovider với PYTHONPATH=src và basetemp riêng. Lần đầu sandbox chặn tạo thư mục tạm. Lần chạy được cấp quyền: 23 passed in 33.99s, exit 0. Phạm vi là các test nhãn, pool và đánh giá VN. Không chạy đánh giá test thật. Bước tiếp: A/B xuất nhãn dev v2 độc lập rồi nhập theo checklist. Session completed; runtime model/effort chưa xác minh.

Kiểm tra kết phiên: scripts/check_project.ps1 PASS, 53 task, 610 liên kết, 82 phiên, NEXT_TASK SG-033.
