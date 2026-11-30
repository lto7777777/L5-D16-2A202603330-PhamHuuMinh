# Day 16 · Đề D · Tìm lỗ hổng độ phủ do ảnh gần trùng

So sánh số ảnh trước khi gộp với số cảnh khác nhau sau khi gộp. Tìm các điều kiện còn thiếu và đề xuất thu bù. Đây là bài làm theo nhóm.

## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề D. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Khai báo các trục trong `protocol.coverage_axes`, ví dụ thời điểm × thời tiết. Trong `evidence/quota.csv`, mỗi dòng ghi một ô cần đo (`cell_id`) và số cảnh mục tiêu (`target`, số nguyên dương). Giữ cả ô có chỉ tiêu nhưng chưa có ảnh.
- Trong `evidence/observations.csv`, điền một dòng cho mỗi cặp mẫu và ô. Ghi `cell_id=unknown` nếu chưa biết điều kiện, hoặc `scene_id=unknown` nếu chưa biết cảnh. Đặt chỉ tiêu cho các ô đã định nghĩa.
- Dùng `scene_basis=verified` khi đã xác minh cảnh. Khi cả `scene_id` và `group_id` của manifest cùng chỉ một cảnh, dùng cùng mã. Dùng `scene_basis=estimate` nếu chỉ có cụm ảnh ước lượng và nêu giới hạn.
- Trong `evidence/pairs.csv`, `grouped` cho biết thuật toán đã gộp cặp hay chưa. `near_duplicate` cho biết kết quả kiểm bằng mắt. Một ca gộp sai có `grouped=true` và `near_duplicate=false`. Nếu chưa gặp ca này, ghi số cặp đã kiểm và giới hạn.
- Báo số ảnh trước gộp, số cảnh sau gộp, số cảnh thiếu từng ô và kế hoạch thu bù. Nếu một cảnh thuộc nhiều ô, tổng thiếu tính theo lượt cảnh trong ô.

## Các cột dễ nhầm

| Trường | Cách điền |
| --- | --- |
| `group_id` | Trong `submission.json` là mã **nhóm học viên**. Trong `data_manifest.csv` là mã **cảnh, chuyến, phiên thu hoặc người tham gia** dùng để gom mẫu liên quan. Dùng `unknown` khi chưa xác định. |
| `sample_id`, `source_item_id` | `sample_id` là mã nhóm đặt để nối manifest với các bảng minh chứng. `source_item_id` là mã mẫu tại nguồn. |
| `role` | `train` = huấn luyện, `dev` = phát triển, `pool` = kho ứng viên hoặc nguồn đang phân tích, `test` = kiểm tra độc lập, `excluded` = loại khỏi thử nghiệm. Tách các nhóm mẫu liên quan khi chúng thuộc những tập cần độc lập. |
| Quyền sử dụng | Ghi nguồn, URL, giấy phép hoặc điều khoản dùng, mục đích dùng, ngày và người kiểm quyền. `rights_status` dùng `allowed`, `review` hoặc `blocked`. `share_allowed` dùng `yes`, `no` hoặc `review`. Đưa mẫu chưa rõ quyền dùng vào `excluded`. Chỉ chia sẻ tư liệu gốc khi có quyền chia sẻ. |
| `seed`, `reference` | `seed` là số nguyên để có thể lặp lại lựa chọn ngẫu nhiên. Dùng `null` cho cách chạy tất định. `reference` ghi vị trí bằng chứng đã kiểm trong báo cáo hoặc tệp được phép chia sẻ. Các cờ trong CSV dùng `true` hoặc `false`. |

## Ví dụ điền mẫu

Các ID, số liệu và nguồn dưới đây là dữ liệu giả lập. Khi nộp, thay bằng dữ liệu của nhóm.

`submission.json`

```json
{
  "schema": "day16-codex-v1",
  "group_id": "NHOM-DEMO",
  "track": "D",
  "status": "completed",
  "protocol": {
    "pool": "kho-demo-v1",
    "evaluation_unit": "scene",
    "baseline": {
      "name": "Đếm ảnh trước khi gộp",
      "seed": null
    },
    "proposed": {
      "name": "Đếm cảnh sau khi gộp",
      "seed": null
    },
    "split_rule": "So sánh hai cách đếm trên cùng tập ảnh và cùng các ô.",
    "verification_rule": "Đối chiếu mã cảnh và xem lại cặp ảnh gần trùng.",
    "scene_basis": "verified",
    "coverage_axes": [
      "thoi_diem",
      "thoi_tiet"
    ],
    "grouping_rule": "Dùng mã cảnh đã xác minh để gộp."
  }
}
```

`data_manifest.csv` minh họa một dòng. Thêm một dòng cho mỗi mẫu dùng trong các bảng minh chứng.

```csv
sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id
img-01,DuLieuDemo,https://example.org/day16-demo,v1,goc-01,2026-11-29,Giay-phep-demo,allowed,lab,2026-11-29,Nguoi-kiem-demo,no,none,,pool,scene-01
```

`evidence/quota.csv`

```csv
cell_id,target
dem_mua,2
dem_suong,1
```

`evidence/observations.csv`

```csv
sample_id,cell_id,scene_id
img-01,dem_mua,scene-01
img-02,dem_mua,scene-01
img-03,unknown,unknown
```

`evidence/pairs.csv`

```csv
left_id,right_id,grouped,near_duplicate,reference
img-01,img-02,true,true,README.md
```

Ô `dem_mua` có 2 ảnh thuộc 1 cảnh, còn thiếu 1 cảnh. Ô `dem_suong` có 0 ảnh, còn thiếu 1 cảnh. `unknown` được báo riêng.

## Khung báo cáo nộp bài

Điền nội dung thật dưới từng mục sau.

### Vấn đề và nghiên cứu

Phạm vi: kho ảnh LiDAR dùng để đo chất lượng gán nhãn 3D của nhóm, tức split val của nuScenes v1.0-trainval, gồm 150 cảnh và 6.019 khung keyframe LIDAR_TOP.

Giả thuyết: con số 6.019 không nói lên độ phủ thật. Mỗi cảnh là một đoạn lái xe 20 giây được cắt keyframe ở 2 Hz, nên hai khung liên tiếp rất giống nhau; lúc xe dừng đèn đỏ thì hai khung cách nhau nửa giây gần như trùng khít. Đếm theo cảnh độc lập thay vì theo ảnh sẽ kéo con số xuống và để lộ những ô điều kiện còn trống.

Tài liệu kỹ thuật đã đọc: Caesar và cộng sự, "nuScenes: A multimodal dataset for autonomous driving", arXiv:1903.11027, bản HTML v3, đọc ngày 30/11/2026. Mục "Scene selection" ghi "we manually select 1000 interesting scenes of 20s duration each"; mục "Data annotation" ghi "we sample keyframes (image, lidar, radar) at 2Hz"; mục "Annotation statistics" cho tỷ lệ tính theo keyframe trên toàn bộ dữ liệu "rain: 19.4%, night: 11.6%" cùng bốn khu vực "Boston: 55%, SG-OneNorth: 21.5%, SG-Queenstown: 13.5%, SG-HollandVillage: 10%"; mục 1.1 ghi giấy phép "CC BY-NC-SA 4.0".

Lý do chọn phương pháp: ma trận độ phủ dựng theo các trục ODD gồm thời điểm, thời tiết và khu vực. Ba trục này đọc thẳng được từ metadata của nuScenes nên không phải gán nhãn thêm. Phần gộp ảnh gần trùng dựa vào vị trí xe, vì nuScenes lưu ego pose cho từng khung và đó là tín hiệu rẻ nhất để trả lời câu hỏi khung này có phải một góc nhìn mới hay không.

### Dữ liệu và quyền sử dụng

Lý do chọn dữ liệu: đây đúng là bộ dữ liệu mà công cụ gán nhãn trước của nhóm chạy trên đó, nên một lỗ hổng độ phủ ở đây ảnh hưởng thẳng tới các chỉ số nhóm sẽ báo cáo.

Cách chia tập: ngưỡng gộp được chọn trên split train (700 cảnh, 28.130 khung, 27.430 cặp liên tiếp), sau đó giữ nguyên và áp cho split val (150 cảnh, 6.019 khung). Hai split không dùng chung cảnh nào nên không rò rỉ giữa tập chọn ngưỡng và tập báo cáo. Điểm này quan trọng vì các khung trong cùng một cảnh gần trùng nhau: chia tập theo ảnh thay vì theo cảnh là rò rỉ ngay lập tức.

Số lượng: 6.019 mẫu trong `data_manifest.csv` và `evidence/observations.csv`, 150 cảnh, 16 ô độ phủ, 19 cặp đã kiểm bằng mắt trong `evidence/pairs.csv`.

Bảng này có bốn chỗ hụt. Nó chỉ tính split val, 700 cảnh train nằm ngoài. Trục thời tiết chỉ có hai giá trị mưa và không mưa: mô tả cảnh của nuScenes không có từ nào chỉ sương mù, nên ô sương trong ví dụ của bài giảng không dựng được từ nguồn này. Nhãn thời điểm và thời tiết đọc từ câu mô tả tự do của cảnh chứ không phải từ một trường có cấu trúc. Và 19 cặp kiểm bằng mắt là mẫu nhỏ, phần lớn lại được chọn có chủ đích vào ca xấu nhất.

Quyền sử dụng: nuScenes phát hành theo CC BY-NC-SA 4.0. Bài này dùng cho học tập, phi thương mại, có ghi nguồn, và phần phái sinh là 19 hình trong `figures/` giữ nguyên giấy phép đó theo điều kiện SA; mỗi hình đã in sẵn dòng nguồn và giấy phép ngay trong ảnh. Không dùng mô hình hay trọng số nào, nên không có giấy phép thứ hai phải xét. Dữ liệu không tự thu nên không có phần đồng ý của người tham gia. `data_manifest.csv` ghi sha256 của từng tệp LiDAR để đối chiếu lại đúng bản đã dùng.

### Cài đặt và chạy lại

Python 3.13.2, numpy 2.2.6, pillow 12.2.0. Không cần GPU và không cần thư viện nào khác.

Bộ dữ liệu gốc mặc định đọc ở `D:/AIA/nuscenes/trainval`. Chạy trên máy khác thì đặt biến môi trường `NUSCENES_DIR` trỏ tới thư mục `trainval`, không phải sửa script; mọi đường dẫn còn lại tính theo vị trí thư mục bài nộp nên clone về là chạy được. Thư mục `work/` đi kèm sẵn ba tệp đầu vào do người làm tạo: `verdicts.csv` là kết quả chấm bằng mắt, `check.csv` và `check_rand.csv` là hai danh sách cặp đem vẽ. Các tệp còn lại trong `work/` do script sinh ra.

Thứ tự chạy:

```
python -I -X utf8 scripts/ego_keyframes.py                   # ego pose cua 34.149 keyframe
python -I -X utf8 scripts/coverage.py                        # gop, dung o do phu, ghi 3 bang
python -I -X utf8 scripts/objmotion.py                       # do chuyen dong doi tuong, luat gop 2
python -I -X utf8 scripts/bev.py work/check.csv work/pairs   # ve hinh de kiem bang mat
```

Cấu hình: ngưỡng gộp 1,0 m và 5 độ; chỉ tiêu 6 cảnh mỗi ô; bán kính xét chuyển động đối tượng 32 m, đặt bằng đúng bán kính của hình vẽ nên người chấm nhìn thấy đúng phạm vi mà con số đo.

Bước chạy lại khi demo: `scripts/coverage.py` in ngay bảng phân bố khoảng di chuyển trên split train và bảng 16 ô độ phủ, mất khoảng ba phút kể cả bước băm sha256; thêm `--no-hash` thì còn khoảng một phút nhưng cột checksum sẽ trống.

### Đối chứng và kết quả

Đối chứng là cách đếm cũ, tức đếm ảnh. Cách đề xuất là đếm cảnh đã xác minh, rồi đếm điểm nhìn sau khi gộp ảnh gần trùng trong từng cảnh. Hai cách chạy trên đúng cùng 6.019 ảnh và cùng 16 ô.

| Cách đếm | Đơn vị | Số đếm | So với số ảnh |
| --- | --- | --- | --- |
| Trước khi gộp | ảnh keyframe | 6.019 | 100% |
| Gộp theo mã cảnh đã xác minh | cảnh | 150 | 2,5%, tức 40,1 ảnh một cảnh |
| Gộp ảnh gần trùng, ngưỡng 1,0 m | điểm nhìn | 4.793 | 79,6% |

Gộp ảnh gần trùng chạm vào 1.226 trong 5.869 cặp liên tiếp, bằng 20,9%. Đổi ngưỡng thì con số đổi nhưng hướng không đổi: 0,5 m còn 4.948 điểm nhìn (82,2%), 1,0 m còn 4.793 (79,6%), 2,0 m còn 4.439 (73,7%).

Ngưỡng 1,0 m chọn trên split train chứ không chọn trên kho: trong 27.430 cặp liên tiếp của split train, 5.022 cặp (18,3%) có xe dịch dưới 0,10 m, cả vùng từ 0,10 đến 1,00 m chỉ chiếm 2.063 cặp (7,5%), rồi mật độ dồn lên ở khoảng 2 đến 5 m với 14.827 cặp (54,0%). Mốc 1,0 m nằm trong vùng trũng giữa hai cụm đó.

Ô độ phủ, chỉ tiêu 6 cảnh mỗi ô, đặt bằng 3 cảnh cho nửa hiệu chỉnh và 3 cảnh cho nửa kiểm tra:

| Ô | Cảnh | Ảnh | Điểm nhìn | Thiếu |
| --- | --- | --- | --- | --- |
| bos_ngay_khong_mua | 53 | 2.122 | 1.407 | 0 |
| bos_ngay_mua | 24 | 968 | 878 | 0 |
| one_ngay_khong_mua | 35 | 1.399 | 1.158 | 0 |
| que_ngay_khong_mua | 23 | 928 | 821 | 0 |
| hol_dem_khong_mua | 12 | 482 | 420 | 0 |
| hol_dem_mua | 3 | 120 | 109 | 3 |
| bos_dem_khong_mua | 0 | 0 | 0 | 6 |
| bos_dem_mua | 0 | 0 | 0 | 6 |
| hol_ngay_khong_mua | 0 | 0 | 0 | 6 |
| hol_ngay_mua | 0 | 0 | 0 | 6 |
| one_dem_khong_mua | 0 | 0 | 0 | 6 |
| one_dem_mua | 0 | 0 | 0 | 6 |
| one_ngay_mua | 0 | 0 | 0 | 6 |
| que_dem_khong_mua | 0 | 0 | 0 | 6 |
| que_dem_mua | 0 | 0 | 0 | 6 |
| que_ngay_mua | 0 | 0 | 0 | 6 |

Thiếu 63 lượt cảnh trên 96 lượt theo chỉ tiêu, và 10 trong 16 ô hoàn toàn trống. Không ô nào mang nhãn `unknown`, vì mọi cảnh đều có khu vực trong `log.json` và có câu mô tả trong `scene.json`. Đặt mức 200 cảnh độc lập mỗi ô như ví dụ trong bài giảng thì không ô nào đạt và tổng thiếu là 3.050 lượt cảnh.

Kiểm chéo nhãn điều kiện bằng một đường khác: tính theo keyframe, kho có mưa 1.088 trên 6.019 (18,1%) và đêm 602 trên 6.019 (10,0%); bài báo nuScenes công bố cho toàn bộ dữ liệu là 19,4% và 11,6%. Phân bố khu vực cũng khớp, 51,3 / 23,2 / 15,4 / 10,0% so với 55 / 21,5 / 13,5 / 10%. Hai con số đến từ hai nguồn độc lập, một bên là cách đọc mô tả cảnh ở đây, một bên là số công bố, nên đây là một phép kiểm tra chéo cho cách đọc nhãn chứ không phải một phép lặp lại.

Đường dẫn bằng chứng: `evidence/quota.csv` 16 ô, `evidence/observations.csv` 6.019 dòng, `evidence/pairs.csv` 19 cặp đã kiểm bằng mắt, `data_manifest.csv` 6.019 dòng kèm sha256 từng tệp LiDAR, `figures/` 19 hình ba ô tương ứng 19 cặp.

### Phân tích lỗi và bước tiếp theo

Ca gộp sai, hình `figures/cap03_gopsai_scene-0276.png`. Xe đứng yên đúng 0,000 m nên luật gộp coi hai khung là một, nhưng nhóm người đi bộ trước mũi xe đã bước tiếp: đối tượng dịch xa nhất trong bán kính 32 m là 6,09 m, và khung sau có thêm 2 đối tượng trong bán kính đó, còn tính cả tầm thì số khung bao tăng từ 73 lên 80. Người gán nhãn vẫn phải vẽ lại, nên gộp ở đây là sai. Nguyên nhân gốc: luật chỉ nhìn chuyển động của xe, không nhìn chuyển động của cảnh.

Mức độ phổ biến: trong 6 cặp lấy ngẫu nhiên từ các cặp đã gộp, 2 cặp sai kiểu này. Trong 5 cặp chọn có chủ đích theo mức lệch lớn nhất thì cả 5 đều sai, nhưng mẫu đó được chọn để đi tìm ca xấu nên không dùng để ước lượng tỷ lệ.

Cách xử lý đã thử và đã đo: luật gộp thứ hai thêm hai điều kiện, không quá 2 đối tượng xuất hiện hoặc biến mất và không đối tượng nào dịch quá 1,0 m, đo bằng `instance_token` trong nhãn gốc nên khớp đúng từng đối tượng chứ không đoán theo số lượng. Luật này chỉ gộp 347 cặp và cho 5.672 điểm nhìn. Đối chiếu với 19 cặp đã kiểm bằng mắt: luật 1 khớp 10 trên 19, luật 2 khớp 12 trên 19. Có cải thiện nhưng chưa giải quyết xong, nên bài này vẫn báo cáo số của luật 1 và để luật 2 ở phần phân tích.

Giới hạn của chính phép kiểm bằng mắt: hình chỉ vẽ bán kính 32 m trong khi nhãn trải tới hơn 50 m. Ở 5 trong 7 cặp mà luật 2 không khớp với mắt, lý do là một đối tượng ở xa dịch từ 1,45 đến 7,55 m trong khi bức hình vẫn trông y hệt, rõ nhất ở `figures/cap08_gopdung_scene-0095.png` với 7,55 m. Nói cách khác, "trông giống nhau" và "không có gì dịch chuyển" là hai câu hỏi khác nhau, và với việc gán nhãn thì câu hỏi thứ hai mới là câu đúng. Người chấm cũng nhìn thấy số liệu in trên hình, nên các nhận định bằng mắt ở đây không hoàn toàn mù.

Một điểm nữa, và đây không phải lỗi: `figures/cap09_botsot_scene-0907.png` và `cap10` có `grouped=false` nhưng nhìn vẫn là cặp gần trùng. Luật gộp so khung hiện tại với mốc neo của nhóm chứ không so với khung liền trước, nên khi xe nhích từng 0,1 m thì tới lúc nào đó vẫn phải mở nhóm mới. Gần trùng là tính chất của một cặp, còn gộp là tính chất của cả chuỗi.

Bước tiếp theo: chạy lại trên split train để có số cho cả 850 cảnh; kiểm bằng mắt trên mẫu ngẫu nhiên lớn hơn và vẽ đủ tầm nhãn thay vì 32 m; tách các ô hiếm thành tập thử thách riêng rồi báo cáo kết quả riêng thay vì gộp vào số tổng; với 10 ô trống thì hoặc thu thêm, hoặc ghi thẳng trong báo cáo chất lượng rằng công cụ chưa có bằng chứng nào cho các điều kiện đó.

Kế hoạch thu bù, xếp theo mức thiếu: sáu ô đêm còn trống ở Boston, One North và Queenstown cần 36 lượt cảnh; tiếp đến là mưa ban đêm ngoài Holland Village; sau đó là mưa ban ngày ở One North và Queenstown. Mỗi ô cần 6 cảnh độc lập, nghĩa là 6 đoạn lái 20 giây ở những địa điểm khác nhau, không phải 6 khung hình liên tiếp của cùng một đoạn.

### Demo và đóng góp

Nhóm này chỉ có một người: Phạm Hữu Minh, mã 2A202603330, làm toàn bộ các phần gồm đọc metadata nuScenes, viết bốn script trong `scripts/`, dựng bảng độ phủ, vẽ và chấm 19 cặp hình, viết báo cáo. Trong `data_manifest.csv` tên này viết không dấu để cột `rights_checked_by` giữ nguyên dạng ASCII, tránh lỗi phông khi mở bằng bảng tính.

Bước đã demo: chạy `python -I -X utf8 scripts/coverage.py`, nó in bảng phân bố khoảng di chuyển trên split train rồi bảng 16 ô độ phủ, sau đó mở `evidence/quota.csv` và `evidence/observations.csv` để đối chiếu.

Giải thích một ca sai: ở `figures/cap03_gopsai_scene-0276.png`, xe không dịch mét nào nên luật gộp nói hai khung là một, nhưng ô chồng khung bao cho thấy nhóm người đi bộ đã bước sang chỗ khác và có thêm đối tượng, tức là vẫn còn việc phải vẽ. Đây là lý do một luật chỉ nhìn chuyển động của xe là chưa đủ.
