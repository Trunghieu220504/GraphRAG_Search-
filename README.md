# GraphRAG Search

Đồ án hỏi đáp giáo trình tiếng Việt bằng đồ thị tri thức. Phiên bản đầu dùng Qwen trên Colab để lập chỉ mục, Neo4j AuraDB lưu dữ kiện, Python duyệt BFS và Ollama sinh đáp án. Không dùng tìm kiếm toàn văn hay vector.

## Chạy thử trên Windows

Thực hiện tại thư mục gốc sau khi cài Python 3.12, Node.js 22.12+ và Git.

~~~powershell
py -3.12 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
& $py -m unittest discover -s tests -v
$env:QA_DEMO="1"
& $py -m uvicorn app.api:app --port 8000
~~~

Mở http://127.0.0.1:8000/docs. POST /ask với {"question":"Kiểm tra","seeds":["TTHCM"],"generate":false}. Trong terminal khác chạy cd web, npm.cmd install, npm.cmd run dev. Mở địa chỉ Vite in ra. Bản thử có 4 node và 3 cạnh tự soạn. Không có số liệu đánh giá thực.

## Chuyển sang dữ liệu riêng

1. Dừng Uvicorn. Chạy Remove-Item Env:QA_DEMO -ErrorAction SilentlyContinue. Sao chép .env.example thành .env và điền thông tin Aura. Không đưa .env lên Git. Đặt GRAPH_NAME=tthcm_pilot_v1.
2. Chạy python -m app.init_data PATH_TO_ZIP, dùng Python trong .venv và gói dữ liệu sạch TTHCM_2021_GraphRAG.zip. Tùy chọn --full dùng toàn bộ tập, cần GRAPH_NAME mới. Mỗi lần chạy tạo data/GRAPH_NAME/source.jsonl và aliases.json.
3. Trong Drive tạo MyDrive/GraphRAG/app, chép __init__.py, common.py và chunk.py từ app vào đó. Chép source.jsonl vào MyDrive/GraphRAG/GRAPH_NAME. Chạy notebooks/index.ipynb trên Colab GPU, đổi run cho khớp. Ô 3 tạo câu và chunk. Gán nhãn độc lập trước khi xem đầu ra LLM. Ô 5 thử 3 đoạn, đổi limit=None để chạy hết. Ô 6 xuất kết quả. Đọc review.json và rejected.jsonl trước khi tiếp tục. Chép sentences.jsonl, chunks.jsonl và facts.jsonl về đúng thư mục dữ liệu.
4. Chạy python -m app.store rồi python -m app.store --import. Mỗi tên đồ thị gắn với một phiên bản dữ liệu. Đổi tên khi thay nội dung. Đồ thị dùng Entity và FACT, lưu câu chứng minh, mã câu, số trang ngay trên cạnh. Không dùng chung schema với các bản mẫu cũ.
5. Cài Ollama, chạy ollama pull qwen2.5:3b. Khởi động lại Uvicorn. Bỏ trống node trên web để lập kế hoạch tự động. Bỏ chọn sinh đáp án và nhập node để chỉ chạy BFS.
6. Tạo scope.json, gold.jsonl, questions.jsonl và answers_gold.jsonl trong thư mục dữ liệu. Xem examples/templates.md. Chạy python -m app.evaluate report cho Index. Chạy python -m app.evaluate predict --tag bfs2 --depth 2. Chấm và lưu grades.jsonl bên cạnh predictions.jsonl, rồi chạy python -m app.evaluate report --tag bfs2. Tải lại web để xem biểu đồ. Mỗi tag dự đoán phải mới.

## Mô-đun

- app/chunk.py chia theo mục, nối câu liên trang và lấy tối đa hai câu trước, không quá 50 token. Mục tiêu 512 token, cho phép một câu riêng dài tới 768 token.
- app/store.py chuẩn hóa bí danh và nhập Aura. app/graph.py tính thống kê, duyệt hai chiều theo tầng, giữ chiều gốc của cạnh.
- app/qa.py gọi Ollama, kiểm tra mã trích dẫn. app/api.py cung cấp /overview và /ask.
- app/evaluate.py đo tập thực thể xuất hiện trong bộ ba, F1 bộ ba, độ bao phủ câu nguồn, thời gian và điểm chấm tay.
- web dùng React, Vite, Cytoscape.js và Recharts. tests chạy độc lập với GPU và database.

## Giới hạn

Cần kiểm tra OCR, chia câu, bí danh và tính đúng nghĩa của trích dẫn. Tên đa nghĩa có thể bị gộp nhầm. Tối đa 15 cạnh mỗi truy vấn. Chưa có xếp hạng, chấm tự luận tự động, LangExtract hoặc BFS-QL. Không có tài liệu gốc, tài khoản hay thông tin bí mật trong repo. Chỉ xử lý tài liệu được phép dùng trên dịch vụ đám mây.
