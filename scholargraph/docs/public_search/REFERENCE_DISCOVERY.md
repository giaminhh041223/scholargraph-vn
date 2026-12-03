# Khám phá bài báo qua tài liệu tham khảo

## Mục tiêu và điểm vào

Từ một kết quả tìm online A, người dùng xem bài B mà A trích dẫn rồi có thể tiếp tục từ B. Mũi tên A → B mang nghĩa A trích dẫn B. Khi bổ sung xếp hạng, mỗi bài mới phải truy ngược được đến truy vấn, bài xuất phát và cạnh nguồn. Phần mở rộng dùng dữ liệu online riêng với snapshot nghiên cứu đã khóa.

| Mốc | Hạng mục và phụ thuộc | Điều kiện nghiệm thu |
|---|---|---|
| 1. Duyệt thủ công | Dùng lại tìm kiếm OpenAlex, transport, rate limit và bộ đọc metadata. Thêm API tra reference theo W-ID và giao diện riêng từ trang chủ. | Từ A mở được B và tiếp tục từ B. Hiện số nguồn báo, giới hạn trang, ID thiếu metadata, thời điểm và nguồn. Lỗi nguồn, hết trang, danh sách rỗng có trạng thái riêng. |
| 2. Lưu và tái sử dụng | Sau mốc 1, lưu bản phản hồi và cạnh theo lần lấy, ghim hash, bổ sung cache TTL phía máy chủ, chống gọi trùng đồng thời và nối thao tác vào thư viện hiện có. Ánh xạ DOI của kết quả arXiv khi có đối chiếu xác định. | Bấm lại trong TTL hoặc khôi phục một lượt đã lưu cho đúng tập cạnh. Cùng một DOI/ID chỉ có một bài, nhiều bài dẫn tới nó vẫn giữ đủ cạnh. |
| 3. Tìm kiếm có mở rộng | Dùng vài bài đầu của tìm kiếm từ khóa làm hạt giống, duyệt theo chiều đi ra một bước. Giới hạn seed, cạnh, số lần gọi và thời gian cho cả truy vấn. Hợp nhất ứng viên; xếp hạng theo truy vấn gốc, ghi nguồn phát hiện. | Một bài ngoài danh sách đầu có thể xuất hiện cùng lý do và đường đi. Bài gặp lại, vòng A → B → A, quota và timeout đều có kiểm thử. Chỉ mở bước thứ hai sau khi đo chi phí bước đầu. |
| 4. Đánh giá và phát hành | Khóa tập truy vấn phát triển, snapshot nguồn, ngân sách và hai cấu hình so sánh trước khi chấm. Gộp ứng viên để chấm mù trên cùng pool. | Báo số bài liên quan mới ngoài baseline, nDCG@10, độ trễ p50/p95, số request, tỷ lệ lỗi và phần thiếu metadata. Cần kết quả đo trước khi kết luận cải thiện chất lượng. |

## Quyết định cho bản đầu

Trang khám phá chỉ tìm seed OpenAlex để có ID dạng W. Mỗi lần chọn bài đọc danh sách referenced_works, loại trùng và cạnh tự trỏ, lấy metadata tối đa 20 ID bằng một truy vấn theo lô. Giữ thứ tự danh sách nguồn. Người dùng chọn bước tiếp và có thể quay lại bằng lịch sử trình duyệt. Hạn mức, retry và deadline của transport công khai áp dụng chung trong tiến trình.

Mốc 1 được kiểm bằng phản hồi tổng hợp có gắn phạm vi test, thử âm qua API/CLI và pilot online nếu nguồn truy cập được. Thông tin còn thiếu về nguồn hoặc đánh giá phải được ghi trong nhật ký.

[Tài liệu OpenAlex về trích dẫn](https://help.openalex.org/data/works/citations/)

## Cách thử mốc 1

Sau khi khởi tạo SQLite và chạy ứng dụng theo README, mở `/explore`. Tìm tên bài *The state of OA: a large-scale analysis of the prevalence and impact of Open Access articles*. Chọn “Xem tài liệu tham khảo”, chọn tiếp một bài con hoặc chuyển trang. Có thể mở trực tiếp `/explore?work=W2741809807`. API tương ứng là `GET /public/references/W2741809807?offset=0`. CLI dùng `.\.venv\Scripts\python.exe scripts/explore_references.py W2741809807`. CLI trả mã 1 khi nguồn lỗi hoặc đầu vào sai.

Mỗi trang tối đa hai lượt tra logic (bài gốc và lô metadata). Transport có thể thử lại trong ngân sách deadline. Trạng thái HTTP phân biệt bài không tồn tại (404), ID hoặc offset sai (422), phản hồi sai schema (502) và lỗi quota/deadline. Kết quả API có mã băm phản hồi và thời điểm truy xuất. Trình duyệt có thể cache trang dữ liệu thành công trong 5 phút.

## Thiết kế tiếp theo và cách chốt từng mốc

- **Lưu cạnh.** Khóa bài theo nguồn và ID. Mỗi lần quan sát lưu ID bài trích dẫn, ID bài được trích dẫn, thời điểm, hash phản hồi và ID snapshot. Ghi tập cạnh cùng snapshot trong một transaction. Nếu lượt tải lỗi giữa chừng, giữ bản hoàn chỉnh trước đó và ghi nhận lỗi. Kiểm thử hai yêu cầu trùng, cache hết hạn và phục hồi sau gián đoạn.
- **Thử thuật toán.** Cấu hình thí điểm đề xuất gồm 3 seed, 1 bước, tối đa 20 reference/seed. Với cách lấy của mốc 1, ngân sách là tối đa 6 lượt tra logic sau tìm seed, trước retry. Hợp nhất theo OpenAlex ID, giữ các seed đã dẫn đến mỗi ứng viên. So baseline từ khóa với biến thể dùng cùng truy vấn, cùng nguồn và cùng cutoff. Chỉ chọn trọng số trên dev.
- **Đánh giá.** Ghi cấu hình, thời gian và snapshot cho mỗi truy vấn. Đếm riêng ứng viên mới, ứng viên mới được người chấm xác nhận liên quan, ứng viên thiếu metadata và lỗi nguồn. Trên dữ liệu có nhãn, tính chênh lệch nDCG@10 theo cặp truy vấn. Tách độ trễ cache nóng và lạnh. Khi chưa có đủ bằng chứng, giữ chế độ khám phá thủ công và báo kết quả thử nghiệm theo đúng phạm vi.
- **Phát hành.** Trước khi bật mở rộng tự động cho người dùng, chạy lại bộ test backend, browser smoke, pilot online và bộ kiểm tra release. Bản đánh giá có thể tái lập phải dùng dữ liệu đã ghim ở mốc 2. Chủ dự án chốt ngân sách API sau khi có số liệu pilot.
