Mẫu định dạng giả định, thay ID và dữ kiện bằng nhãn thủ công. Mỗi đối tượng JSONL ghi đúng một dòng.

- scope.json: `{"core":["S000001","S000002"]}`
- gold.jsonl: `{"s":"A","r":"HAS_BASIS","o":"B","refs":["S000002"]}`
- questions.jsonl: `{"id":"Q001","question":"A có cơ sở nào?","type":"short"}`
- answers_gold.jsonl: `{"id":"Q001","answer":"B","refs":["S000002"]}`
- results/GRAPH_NAME/TAG/grades.jsonl: `{"id":"Q001","score":1,"reason":"Đủ ý"}`

Gán tất cả bộ ba trong phạm vi. Khi một dữ kiện dùng nhiều câu, chọn phạm vi bao trọn các câu đó. F1 tên và bộ ba dùng so khớp chính xác sau chuẩn hóa khoảng trắng, chữ hoa và NFC. Bộ chấm Query đọc refs để tính Recall, điểm đúng do người đánh giá nhập. Câu lỗi chấm 0. Dùng score 0, 0.5 hoặc 1.
