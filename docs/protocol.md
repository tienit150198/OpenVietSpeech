# Đánh giá nhận dạng tiếng Việt theo vùng

## Chọn mẫu

Thử trước với ít nhất 3 người mỗi vùng, mỗi người 5 câu, tổng cộng 45 đoạn. Đây là bước kiểm tra quy trình. Cần mẫu lớn hơn và đa dạng hơn trước khi kết luận về một vùng. Dùng nhãn do người nói tự cung cấp hoặc do bộ dữ liệu công bố, không đoán từ tên người hay địa chỉ.

- Dùng mã ngẫu nhiên cho đoạn ghi âm. Giữ thông tin đồng ý, mã người nói và quyền sử dụng trong hồ sơ riêng.
- Mỗi người chỉ thuộc một tập huấn luyện, phát triển hoặc kiểm tra. Loại đoạn trùng và đoạn cắt từ cùng bản ghi giữa các tập.
- Cân bằng số người, thời lượng, chất lượng mic và thể loại câu giữa các vùng. Ghi rõ đó là giọng đọc hay hội thoại.
- Thử cả câu chứa tên riêng, số, từ vùng miền và từ tiếng Anh. Chép đúng lời người nói, giữ từ địa phương.
- Dùng cùng tập kiểm tra cho mọi mô hình. Chốt quy tắc trước khi xem kết quả. Dùng tập phát triển để chọn cấu hình.

## Tệp đầu vào

CSV UTF-8, hàng đầu là tên cột. Đặt nội dung có dấu phẩy trong ngoặc kép. Mỗi dòng có một `id` duy nhất, `region` thuộc `north`, `central`, `south`, `unknown`, và bản chuẩn `reference`. Thêm cột `audio` để chạy mô hình hoặc `hypothesis` để chấm bản chép sẵn. Một dự đoán rỗng vẫn được tính là bỏ sót toàn bộ câu.

## Cách đọc kết quả

- Chuẩn hóa chữ thường, Unicode NFC, chuyển dấu câu thành khoảng trắng và gộp khoảng trắng. Dấu thanh được giữ lại. Không chuyển số sang chữ.
- WER tính theo đơn vị ngăn cách bởi khoảng trắng, thường gần với âm tiết tiếng Việt. CER tính theo ký tự Unicode sau khi bỏ khoảng trắng.
- Mỗi tỷ lệ bằng 100 lần tổng số phép thêm, xóa và thay thế tối thiểu chia cho tổng số đơn vị tham chiếu. Tính khoảng cách từng câu rồi cộng tử và mẫu. Lỗi chèn nhiều có thể làm tỷ lệ vượt 100%.
- Báo cáo WER từng vùng, vùng có WER lớn nhất và chênh lệch lớn nhất trừ nhỏ nhất theo điểm phần trăm. Chỉ so sánh ba miền khi có đủ cả ba. Nhóm chưa rõ vùng chỉ góp vào tổng và chỉ số riêng của nhóm đó.
- RTF bằng thời gian chạy chia thời lượng âm thanh, gồm đọc WAV sau một lượt làm nóng, bỏ thời gian tải mô hình. RTF dưới 1 nghĩa là chạy nhanh hơn thời lượng bản ghi. Bộ nhớ đỉnh chỉ tính phần PyTorch cấp phát trên GPU.

## Trước khi chia sẻ

Ghi phiên bản mô hình, mã commit, thư viện, phần cứng, số người và thời lượng mỗi vùng. Soát các lỗi dấu thanh, số và tên riêng. Chỉ công bố thống kê tổng hợp khi đủ quyền. Không dùng dữ liệu doanh nghiệp hoặc chuyển bản ghi ra nước ngoài chỉ vì đã có thể truy cập tệp.
