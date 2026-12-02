# Day 16 · Đề A · Tìm thêm ảnh có người nhỏ bị bỏ sót

Tìm thêm ảnh chứa người nhỏ mà mô hình đã bỏ sót. So sánh cách tìm của nhóm với chọn ngẫu nhiên. Đây là bài làm theo nhóm.

## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề A. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Trong `protocol.target_failure`, định nghĩa người nhỏ và thế nào là một ca bỏ sót. Nếu dùng mô hình phát hiện, ghi phiên bản, ngưỡng tin cậy và ngưỡng IoU (độ chồng giữa hai khung bao) dùng để xác minh.
- Chọn cùng `K` ảnh từ cùng kho ứng viên cho hai cách. Dùng chọn ngẫu nhiên làm đối chứng. Tách tập dùng để phát triển phương pháp khỏi kho ứng viên. Nếu giả lập kho chưa gán nhãn, chỉ mở nhãn sau khi đã chốt danh sách.
- Điền `evidence/selected.csv`. Đặt `method=baseline` cho chọn ngẫu nhiên và `method=proposed` cho cách của nhóm. Đánh `rank` từ 1 đến `K` riêng cho mỗi cách. `verified=true` khi ảnh có lỗi mục tiêu đã xác minh, `false` khi đã kiểm và ảnh không có lỗi đó.
- Báo tỷ lệ ảnh có lỗi mục tiêu cho từng cách và mức chênh theo điểm phần trăm. Nếu đối chứng bằng 0, chỉ báo chênh lệch. Minh họa ít nhất **3 ảnh** đúng hoặc sai bằng tư liệu được phép chia sẻ.

## Các cột dễ nhầm

| Trường | Cách điền |
| --- | --- |
| `group_id` | Trong `submission.json` là mã **nhóm học viên**. Trong `data_manifest.csv` là mã **cảnh, chuyến, phiên thu hoặc người tham gia** dùng để gom mẫu liên quan. Dùng `unknown` khi chưa xác định. |
| `sample_id`, `source_item_id` | `sample_id` là mã nhóm đặt để nối manifest với các bảng minh chứng. `source_item_id` là mã mẫu tại nguồn. |
| `role` | `train` = huấn luyện, `dev` = phát triển, `pool` = kho ứng viên hoặc nguồn đang phân tích, `test` = kiểm tra độc lập, `excluded` = loại khỏi thử nghiệm. Mẫu trong danh sách đã chọn phải thuộc `pool`. Tách các nhóm mẫu liên quan khi chúng thuộc những tập cần độc lập. |
| Quyền sử dụng | Ghi nguồn, URL, giấy phép hoặc điều khoản dùng, mục đích dùng, ngày và người kiểm quyền. `rights_status` dùng `allowed`, `review` hoặc `blocked`. `share_allowed` dùng `yes`, `no` hoặc `review`. Đưa mẫu chưa rõ quyền dùng vào `excluded`. Chỉ chia sẻ tư liệu gốc khi có quyền chia sẻ. |
| `seed`, `reference` | `seed` là số nguyên để có thể lặp lại lựa chọn ngẫu nhiên. Dùng `null` cho cách chạy tất định. `reference` ghi vị trí bằng chứng đã kiểm trong báo cáo hoặc tệp được phép chia sẻ. Các cờ trong CSV dùng `true` hoặc `false`. |

## Ví dụ điền mẫu

Các ID, số liệu và nguồn dưới đây là dữ liệu giả lập. Khi nộp, thay bằng dữ liệu của nhóm.

`submission.json`

```json
{
  "schema": "day16-codex-v1",
  "group_id": "NHOM-DEMO",
  "track": "A",
  "status": "completed",
  "protocol": {
    "pool": "kho-demo-v1",
    "evaluation_unit": "image",
    "baseline": {
      "name": "Lấy mẫu ngẫu nhiên",
      "seed": 16
    },
    "proposed": {
      "name": "Tìm ảnh tương tự",
      "seed": null
    },
    "split_rule": "Tách tập dev khỏi kho ứng viên theo cảnh.",
    "verification_rule": "Đối chiếu nhãn gốc và dự đoán sau khi khóa danh sách. Ngưỡng tin cậy 0,30 và IoU 0,50.",
    "k": 2,
    "target_failure": "Ảnh có ít nhất một người cao dưới 32 px mà detector bỏ sót."
  }
}
```

`data_manifest.csv` minh họa một dòng. Thêm một dòng cho mỗi mẫu dùng trong các bảng minh chứng.

```csv
sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id
img-01,DuLieuDemo,https://example.org/day16-demo,v1,goc-01,2026-11-29,Giay-phep-demo,allowed,lab,2026-11-29,Nguoi-kiem-demo,no,none,,pool,scene-01
```

`evidence/selected.csv`

```csv
method,rank,sample_id,verified,reference
baseline,1,img-02,false,README.md
baseline,2,img-03,false,README.md
proposed,1,img-01,true,README.md
proposed,2,img-02,false,README.md
```

Kết quả ví dụ: đối chứng 0/2, cách của nhóm 1/2, chênh lệch **+50 điểm phần trăm**.

## Khung báo cáo nộp bài

Điền nội dung thật dưới từng mục sau.

### Vấn đề và nghiên cứu

Thí nghiệm tìm ảnh có ít nhất một người cao dưới 32 pixel trên ảnh gốc mà YOLO11n bỏ sót ở ngưỡng tin cậy 0,30. Giả thuyết là ảnh có nhiều khung người nhỏ với độ tin cậy từ 0,10 đến dưới 0,30 có khả năng chứa lỗi này cao hơn ảnh chọn ngẫu nhiên. Tài liệu Ultralytics mô tả cách lấy tọa độ khung theo pixel và điểm tin cậy cho từng dự đoán. Hai đầu ra đó cho phép xếp ảnh mà chưa cần đọc nhãn. [Tài liệu mô hình YOLO11](https://docs.ultralytics.com/models/yolo11) · [Tài liệu Predict](https://docs.ultralytics.com/modes/predict)

### Dữ liệu và quyền sử dụng

Dùng COCO 2017 `val2017` vì có nhãn khung người và kích thước ảnh gốc để kiểm tra tiêu chí 32 px. Rà soát quyền sử dụng xác định 5 trong 5.000 ảnh có metadata Flickr Commons ghi “No known copyright restrictions” mà chưa có điều khoản cụ thể cho từng ảnh. Năm ảnh được đánh dấu `review` và `excluded`. Kết quả bên dưới dùng cùng kho 4.995 ảnh cho cả hai cách. Danh sách được chốt lại từ dự đoán đã lưu, với thay đổi duy nhất ở kho ứng viên dựa trên metadata giấy phép. Quy tắc xếp hạng và ngưỡng được định trước, không hiệu chỉnh trên nhãn của kho. Một ảnh trong kho được dùng kiểm tra cài đặt YOLO. COCO không cung cấp mã cảnh phù hợp trong tệp này nên `group_id` của mẫu ghi `unknown`. Bài chưa có tập kiểm tra độc lập. [Trang dữ liệu COCO](https://cocodataset.org/#download)

`data_manifest.csv` ghi nguồn Flickr, giấy phép theo metadata COCO và SHA-256 của từng ảnh. Ảnh gốc dùng cho phân tích cục bộ. Bài nộp dùng sơ đồ dựng từ nhãn và dẫn tới ảnh tại nguồn. Nhãn COCO có giấy phép CC BY 4.0. Gói nhãn tải từ bản sao trên GitHub do URL tải trực tiếp gặp lỗi chứng chỉ. YOLO11n dùng bản trọng số `v8.4.0` của Ultralytics, theo AGPL-3.0. [Điều khoản COCO](https://cocodataset.org/dataset/termsofuse.htm) · [Bản sao gói nhãn](https://github.com/kulogix/dataset-multimodal-multilingual/blob/main/assets/coco/annotations_trainval2017.zip) · [Giấy phép mô hình](https://docs.ultralytics.com/models/yolo11/#faq)

### Cài đặt và chạy lại

Lần chạy dùng Windows, Python 3.13.8, PyTorch 2.15.0+cpu và Ultralytics 8.4.215. Giải nén ảnh vào `data/val2017/`, đặt nhãn tại `data/annotations/instances_val2017.json` và trọng số tại `models/yolo11n.pt`. Chạy từ thư mục gốc theo thứ tự dưới đây. [Trọng số YOLO11n v8.4.0](https://github.com/ultralytics/assets/releases/download/v8.4.0/yolo11n.pt)

```powershell
py -m pip install ultralytics==8.4.215
py -X utf8 scripts/demo_yolo.py
py -X utf8 scripts/select_images.py
py -X utf8 scripts/verify_images.py
py -X utf8 scripts/build_evidence.py
```

`demo_yolo.py` tạo ảnh dự đoán trong `results/demo_yolo/`. `select_images.py` chạy ở kích thước đầu vào 640, giữ dự đoán lớp người từ ngưỡng 0,10, lưu tọa độ và điểm vào `results/predictions.jsonl`, rồi ghi `selections/locked.csv`. Chỉ bước xác minh mới mở tệp nhãn. Cấu hình thí nghiệm nằm trong [submission.json](submission.json).

### Đối chứng và kết quả

Đối chứng lấy ngẫu nhiên 20 ảnh không hoàn lại với seed 16. Cách đề xuất xếp ảnh theo số khung dự đoán người cao dưới 32 px có điểm từ 0,10 đến dưới 0,30, xử lý đồng hạng theo `sample_id` tăng dần và lấy 20 ảnh đầu. Khi xác minh, ghép một-một các dự đoán từ ngưỡng 0,30 với nhãn người riêng lẻ (`iscrowd=0`) ở IoU từ 0,50. Đơn vị đếm là ảnh có ít nhất một nhãn người dưới 32 px chưa ghép.

| Cách chọn | Ảnh có lỗi mục tiêu trên số ảnh đã kiểm | Tỷ lệ |
| --- | ---: | ---: |
| Ngẫu nhiên (`baseline`) | 2/20 | 10% |
| Đề xuất (`proposed`) | 20/20 | 100% |

Chênh lệch quan sát được là **+90 điểm phần trăm**. [Danh sách đã chốt](selections/locked.csv) · [Kết quả từng ảnh](evidence/selected.csv) · [Tọa độ khung bị bỏ sót](evidence/verification.json)

### Phân tích lỗi và bước tiếp theo

Ba ca dưới đây được minh họa bằng sơ đồ khung nhãn trên đúng hệ tọa độ của ảnh gốc. Khung đỏ là người nhỏ bị bỏ sót. Khung xanh là các nhãn người còn lại. Sơ đồ được dựng từ nhãn của COCO Consortium (CC BY 4.0), có thêm màu để phân biệt kết quả xác minh. Cột cuối dẫn đến ảnh tại nguồn để đối chiếu.

| Mẫu | Kết quả xác minh | Minh họa và ảnh nguồn |
| --- | --- | --- |
| `000000364884` | `proposed`, 11 người nhỏ bị bỏ sót | [Sơ đồ](evidence/case-000000364884.svg) · [Ảnh nguồn](https://farm1.staticflickr.com/41/102170614_3fe1c91d13_z.jpg) |
| `000000356387` | `proposed`, 9 người nhỏ bị bỏ sót | [Sơ đồ](evidence/case-000000356387.svg) · [Ảnh nguồn](https://farm4.staticflickr.com/3013/3055048577_d0063c6acb_z.jpg) |
| `000000005001` | `baseline`, không có người nhỏ bị bỏ sót theo tiêu chí | [Sơ đồ](evidence/case-000000005001.svg) · [Ảnh nguồn](https://farm6.staticflickr.com/5298/5457068434_0929d78491_z.jpg) |

Bản hiện tại có ba sơ đồ và liên kết ảnh nguồn. Chưa xác nhận đủ thông tin ghi công để đính kèm ảnh gốc vào bài nộp.

Phương pháp ưu tiên ảnh có tín hiệu yếu từ detector, vì vậy ảnh mà detector hoàn toàn không tạo khung ở ngưỡng 0,10 có thể bị xếp thấp dù có người nhỏ bị bỏ sót. Điểm theo số khung cũng có thể ưu tiên ảnh đông người. Tỷ lệ 20/20 mô tả 20 ảnh đứng đầu trong lần chạy này. Có thể kiểm chứng độ ổn định bằng nhiều seed đối chứng, nhiều giá trị `K` đã định trước và một kho ảnh độc lập.

### Demo và đóng góp

Trần Hữu Thủy (`2A202604042`) thực hiện bài cá nhân và chuẩn bị dữ liệu COCO. Codex hỗ trợ soạn cấu hình, viết và chạy mã, tạo minh chứng và soạn báo cáo. Demo cục bộ đã chạy YOLO11n trên ảnh `000000000139` và lưu ảnh có hai khung dự đoán người trong `results/demo_yolo/`. Khi demo phần xác minh, chạy `verify_images.py` sau bước chọn ảnh rồi mở ca `000000364884`. Ca này có 11 khung nhãn người nhỏ chưa được ghép với dự đoán đạt cả ngưỡng tin cậy và IoU.
# K5-L2B-Day16-TranHuuThuy-2A202604042-DeA
