# WebVault Smart Search (Hybrid 2 Tầng) - Bản Thiết Kế Sản Phẩm (Design Doc)

> **Chuẩn thẩm định:** Y Combinator Office Hours (Chế độ Hybrid: Công cụ chốt sale nội bộ & Thư viện gửi khách hàng)
> **Ngày lập:** 12/12/2026
> **Trạng thái:** Chờ duyệt trước khi viết code (Zero-Code Phase)

---

## 0. Phản Biện Thẳng Chuẩn Y Combinator (Tại sao không dùng Algolia hay phụ thuộc 100% vào API?)

1. **Đối thủ thật sự không phải công cụ tìm kiếm khác, mà là "5 giây nóng trên Zalo":**
   - Khi khách nhắn Zalo xin mẫu web, bạn (hoặc sale) cần gõ 1 từ quen tay (`photo`, `spa`, `nha khoa`, `luxury`) và lấy được ảnh/link trong **dưới 3 giây**.
   - Nếu đẩy 100% lượt tìm qua API AI: mỗi lần gõ phải chờ 400–800ms, tốn quota, lộ API Key nếu nhúng trực tiếp vào HTML, và **nguy hiểm nhất là khi API lỗi hoặc hết hạn mức thì thanh tìm kiếm tê liệt hoàn toàn**.
2. **Bẫy làm lố kỹ thuật (Over-engineering) với Algolia / Meilisearch / Vector DB riêng:**
   - Các hệ thống Search Server sinh ra cho kho 100.000 – 10.000.000 sản phẩm. Kho WebVault hiện có **123 mẫu** (3 năm tới khoảng **500 – 1.000 mẫu**, tổng dữ liệu chữ chưa tới 300 KB). Trình duyệt quét toàn bộ 1.000 mẫu chỉ mất **dưới 1 mili-giây**. Dựng server tìm kiếm riêng chỉ tạo thêm gánh nặng bảo trì và chi phí hàng tháng mà không thông minh hơn.
3. **Điểm mà AI API thực sự tạo ra "đột phá chốt sale" (5% ca khó nhưng mang lại tiền):**
   - Tìm kiếm không API giỏi ở tốc độ **0 giây** cho từ khóa ngành/thương hiệu/phong cách đã biết, nhưng sẽ bí khi bạn dán nguyên câu chat của khách vào, ví dụ: *"Anh cần làm web bán máy lọc nước ion kiềm Nhật Bản tầm giá 50 triệu, nhìn uy tín chuẩn y tế"* (kho 123 mẫu chưa hề có ngành máy lọc nước).
   - Đây mới là lúc **Tầng 2 (AI Tư Vấn Chọn Mẫu qua Cloudflare Worker miễn phí)** phát huy sức mạnh: AI đọc hiểu mô hình kinh doanh (sản phẩm giá trị cao, cần niềm tin kỹ thuật & đặt lịch tư vấn) → tự nhặt ra 3–5 mẫu có **khung chuyển đổi sát nhất** trong kho 123 mẫu và viết sẵn 1 câu giải thích để bạn gửi khách.

---

## 1. Vấn đề & Khách hàng mục tiêu

- **Vấn đề cốt lõi cần giải quyết:**
  1. Gõ từ khóa tiếng Anh thông dụng (`photo`, `dental`, `furniture`, `minimalist`), gõ sai 1 ký tự (`haselblad`) hoặc gõ kết hợp (`nội thất luxury`) bị trả về **0 kết quả** dù trong kho đã có mẫu.
  2. Gõ đúng ngành hẹp (`máy ảnh`) lại bị kéo lẫn **14 mẫu bàn phím & chuột gaming** vào nhóm "Khớp đúng" do đang gộp chung rổ ngách.
  3. Khi khách hỏi một ngành hoàn toàn mới chưa có trong 123 mẫu, thanh tìm kiếm hiện màn hình trắng *"Không tìm thấy mẫu phù hợp"*, làm đứt mạch tư vấn chốt khách.
- **Đối tượng sử dụng cụ thể:**
  - **Người dùng số 1 (Tần suất hàng ngày):** Chủ dịch vụ thiết kế website / người tư vấn đang chat trực tiếp với khách qua Zalo, Messenger cần tìm nhanh 1–5 mẫu để bấm *Copy Ảnh FB* hoặc *Tạo Gói Gửi Khách*.
  - **Người dùng số 2:** Khách hàng doanh nghiệp được gửi link WebVault, tự gõ ngành nghề của họ vào ô tìm kiếm để xem mẫu.
- **Cách họ đang xử lý hiện tại (Status Quo):**
  - Khi gõ `photo` không ra, phải xóa ô tìm kiếm, kéo thanh danh mục bên trái dò bằng mắt qua 29 nhóm ngành để tìm mục *"Máy Chụp Ảnh & Thiết Bị Nhiếp Ảnh"*, hoặc nhớ tên riêng thương hiệu (`Hasselblad`) để gõ lại. Với ngành chưa có trong kho thì phải tự nhớ trong đầu xem mẫu ngành khác nào có bố cục tương tự để mở lấy link.

---

## 2. Giải pháp cốt lõi (MVP Wedge — Kiến trúc Tìm kiếm Kép 2 Tầng)

### Tính năng sống còn (Phải có ngay):

- **Tầng 1 — Instant Smart Search V2 (Chạy ngay trong trình duyệt, 0ms, 0 API, không bao giờ sập):**
  1. **Tách ngách độc lập (Micro-Niche Isolation):** Tách riêng `Máy ảnh & Nhiếp ảnh`, `Đồng hồ`, `Fitness & Gym`, `Phong thủy`, `Viễn thông`... khỏi các rổ gộp chung để gõ `photo` / `camera` chỉ ra đúng mẫu nhiếp ảnh ở mục *Khớp đúng*.
  2. **Làm giàu từ khóa song ngữ 100% kho (123/123 mẫu):** Phủ đầy đủ từ khóa Anh – Việt, sản phẩm con, mô hình web (`landing page`, `ecommerce`, `b2b`, `portfolio`) và phong cách (`luxury`, `minimalist`, `dark mode`, `scandinavian`) cho toàn bộ 123 mẫu hiện có + tự động hóa cho mẫu thứ 124 trở đi.
  3. **Chống gõ sai chính tả & gõ tắt (Fuzzy + Prefix Scoring):** Chấp nhận sai 1–2 ký tự (`haselblad` → `Hasselblad`) và khớp tiền tố khi đang gõ dở, chấm điểm xếp hạng đa từ chuẩn xác.

- **Tầng 2 — AI Tư Vấn Chọn Mẫu theo Nhu Cầu Khách (Tùy chọn bật thêm qua Cloudflare Worker + Gemini Flash-Lite miễn phí):**
  1. Chỉ kích hoạt khi: **(a)** Tầng 1 trả về 0 mẫu khớp trực tiếp, hoặc **(b)** Người dùng bấm nút `✨ AI Gợi ý mẫu theo nhu cầu khách` khi dán nguyên tin nhắn dài của khách hàng.
  2. **Cloudflare Worker trung gian (Free Tier 100.000 lượt/ngày):** Giấu kín 100% API Key trên máy chủ Edge (tuyệt đối không lộ key trong mã nguồn GitHub Pages), gửi danh sách tóm tắt siêu gọn của kho mẫu lên Gemini Flash-Lite và trả về trong ~0.4–0.8 giây:
     - Top 3–6 mẫu phù hợp nhất về **bố cục giao diện & phễu chuyển đổi (CRO)**.
     - Nhãn giải thích ngắn trên từng thẻ (ví dụ: *"Cùng bố cục sản phẩm kỹ thuật cao cấp & phễu tư vấn"*).

### Những thứ KHÔNG LÀM ở giai đoạn này (Out of scope):
- **Không** thuê hay dựng Search Server trả phí (Algolia, Typesense, Meilisearch, Pinecone, Supabase).
- **Không** nhúng mô hình AI chạy trực tiếp trong trình duyệt (Transformers.js / WebGPU nặng 30–80MB làm đơ máy điện thoại của khách).
- **Không** bắt mọi lượt gõ phím thông thường phải chờ gọi API mạng.
- **Không** nhúng trực tiếp API Key vào file `index.html` công khai trên GitHub.

---

## 3. Luồng trải nghiệm người dùng (User Flow)

1. **Luồng 1 (95% trường hợp — Tìm nhanh theo từ khóa):**
   `Gõ "photo" / "haselblad" / "nội thất luxury"` → **Tầng 1 trả kết quả tức thì (1ms)** → Nhóm **Khớp đúng** hiện đúng mẫu Hasselblad (không dính bàn phím gaming), nhóm **Mẫu cận ngách** bên dưới gợi ý thêm các mẫu showroom flagship sang trọng → Bấm **Copy Ảnh FB** gửi khách ngay.

2. **Luồng 2 (5% trường hợp — Ngành lạ chưa có trong kho hoặc dán tin nhắn của khách):**
   `Dán: "web bán máy lọc nước ion kiềm Nhật cao cấp"` → Tầng 1 thấy chưa có ngành trùng tên → Tự động (hoặc 1-click) gọi **Tầng 2 (AI Tư Vấn Mẫu)** trong ~0.5s → Hiển thị **4 mẫu có khung chuyển đổi chuẩn nhất** kèm dòng gợi ý lý do chọn mẫu → Bạn chọn tick vào **Tạo Gói Gửi Khách** trong 10 giây.

---

## 4. Kiến trúc kỹ thuật tối giản

- **Frontend:** Giữ nguyên kiến trúc 1 file tĩnh `index.html` trên GitHub Pages (0 phụ thuộc thư viện ngoài, tốc độ mở trang cực nhanh).
- **Dữ liệu chỉ mục (Build-time Enrichment):** Script Python nội bộ trong `_Luu_Tru_Ky_Thuat/01_Scripts_Bo_Tro/` tự động kiểm tra và sinh bộ thẻ `search_tags` song ngữ Anh–Việt + phong cách cho 100% mẫu trong `WEBSITES_DATA`.
- **Backend mỏng cho Tầng 2 (Nếu chọn triển khai cả Tầng 2):** 01 Cloudflare Worker (~60 dòng code, gói Free trọn đời) giữ biến môi trường `GEMINI_API_KEY`, giới hạn CORS chỉ cho phép domain WebVault gọi, kèm bộ nhớ đệm (Cache) theo câu truy vấn để câu hỏi lặp lại trả về trong 10ms và không tốn quota.
- **Các rủi ro kỹ thuật cần lưu ý & Cách khóa rủi ro:**
  - *Rủi ro mất mạng / Worker hết quota:* Vì Tầng 1 chạy độc lập 100% ở trình duyệt nên kể cả khi Tầng 2 tắt hoặc đứt mạng, thanh tìm kiếm vẫn hoạt động mượt mà với bộ đề xuất cận ngách có sẵn (Graceful Fallback).
  - *Rủi ro spam endpoint Worker:* Khóa cứng `Origin` domain GitHub Pages + giới hạn độ dài câu tìm kiếm tối đa 150 ký tự + Rate Limit theo IP trên Cloudflare.

---

## 5. Tiêu chí hoàn thành (Definition of Done)

Tính năng được coi là hoàn tất và sẵn sàng sử dụng thực tế khi vượt qua bộ bài test sau:
1. **Test song ngữ & đúng ngách:** Gõ `photo`, `photography`, `camera`, `máy ảnh` → Hiện đúng **Hasselblad** ở nhóm *Khớp đúng*, **0 mẫu bàn phím/chuột gaming** bị lọt vào nhóm *Khớp đúng*.
2. **Test sai chính tả & gõ tắt:** Gõ `haselblad`, `mercedez`, `logictic`, `nhiep a` → Vẫn nhận diện và đưa đúng mẫu lên đầu.
3. **Test tìm theo phong cách & loại web:** Gõ `minimalist`, `luxury`, `dark mode`, `landing page ô tô`, `b2b` → Lọc đúng các mẫu khớp cả ngành lẫn phong cách thiết kế.
4. **Test 100% độ phủ dữ liệu:** Toàn bộ 123/123 mẫu trong kho đều có đầy đủ bộ từ khóa tìm kiếm Anh – Việt (không còn mẫu nào bị bỏ trống thẻ như trước).
5. **(Nếu bật Tầng 2 AI Worker) Test ngành ngoài kho:** Nhập 5 ngành chưa từng có trong kho (ví dụ: *máy lọc nước ion kiềm*, *văn phòng luật sư*, *phòng khám mắt*, *xuất khẩu gỗ viên nén*, *studio váy cưới*) → AI trả về Top 3–6 mẫu có bố cục chuyển đổi phù hợp trong dưới 1 giây kèm lý do rõ ràng, không lộ API Key trên trình duyệt.
