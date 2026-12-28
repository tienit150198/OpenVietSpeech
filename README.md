# OpenVietSpeech

**Tiếng Việt ba miền qua cùng một bài kiểm tra nhận dạng giọng nói.**

OpenVietSpeech đo xem hệ thống chuyển giọng nói thành văn bản (STT) thường nghe sai ở đâu và mức chênh lệch giữa các vùng ra sao. Dự án ưu tiên STT tiếng Việt. Tổng hợp giọng nói (TTS) là hướng phát triển sau.

**Hiện trạng** — Đã có công cụ chấm bản chép lời và mã thử nghiệm chạy mô hình trên máy cá nhân. Chưa phát hành trọng số tự huấn luyện hay kết quả trên người nói thực.

[English guide](docs/english.md) · [Quy trình đánh giá](docs/protocol.md)

## Chạy thử trong một phút

Chỉ cần Python 3.10 trở lên. Hai lệnh này chạy ngoại tuyến, không cần GPU.

```sh
python score.py examples/demo.csv
python -m unittest discover -s tests -v
```

Tệp minh họa gồm ba câu tự viết. Trong câu “Trời hôm nay có mưa”, nếu mô hình ghi “mua” thì sai 1 trong 5 đơn vị cách nhau bằng khoảng trắng. WER của câu là 20%. Các con số trong ví dụ chỉ dùng để kiểm tra cách tính.

| Công cụ | Chức năng |
| --- | --- |
| [score.py](score.py) | Tính WER và CER toàn bộ tập và từng vùng từ CSV |
| [run_asr.py](run_asr.py) | Chạy thử Qwen3-ASR hoặc PhoWhisper, xuất kết quả và thời gian |
| [examples/manifest.csv](examples/manifest.csv) | Mẫu danh sách tệp ghi âm, không kèm bản ghi |

## Chạy trên âm thanh của bạn

1. Dùng môi trường Python riêng. Cài [PyTorch](https://pytorch.org/get-started/locally/) và torchaudio cùng phiên bản tương thích GPU. Cài phần còn lại bằng `python -m pip install -r requirements-asr.txt`. Nếu môi trường Windows gặp lỗi thư viện âm thanh, thử Linux hoặc WSL2.
2. Sao chép mẫu thành `data/manifest.csv`, đặt WAV trong `data/audio/`. Thay từng hàng bằng bản ghi đã được phép sử dụng và lời chép chính xác. Dùng mono PCM16, 16 kHz, tối đa 25 giây mỗi đoạn. Đường dẫn tính từ thư mục chứa CSV.
3. Kiểm tra dữ liệu trước khi tải mô hình. Cờ `--check` chỉ dùng thư viện chuẩn.

```sh
python run_asr.py data/manifest.csv runs/check --check
python run_asr.py data/manifest.csv runs/qwen06 --model qwen-small
python run_asr.py data/manifest.csv runs/qwen17 --model qwen-large
python run_asr.py data/manifest.csv runs/pho --model pho
```

Lần đầu mỗi mô hình sẽ tải trọng số từ Hugging Face. Mỗi lần chạy cần thư mục kết quả mới. Xem `metrics.json` và giữ kín `predictions.csv` vì nó có bản chép lời. Kiểm tra lại bằng `python score.py runs/qwen06/predictions.csv`.

## Đóng góp

Có thể đóng góp bằng ca kiểm thử, mô tả lỗi và câu giả lập. Xin đừng đưa ghi âm, nội dung cuộc gọi, thông tin cá nhân hoặc dữ liệu nội bộ vào issue hay pull request.

Mã nguồn đang công khai và chưa chọn giấy phép sử dụng lại. Các mô hình và bộ dữ liệu bên ngoài có điều khoản riêng.
