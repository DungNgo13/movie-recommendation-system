# Bộ Câu Hỏi Khảo Sát Sau Trải Nghiệm — M08 (`M08_SURVEY_QUESTIONS.md`)

> **Không điền sẵn câu trả lời.** Mọi dữ liệu thực tế sau khi thu thập được nhập vào [`M08_RAW_DATA.xlsx`](./M08_RAW_DATA.xlsx).

## 1. Thang đo độ khả dụng hệ thống chuẩn — System Usability Scale (SUS, Brooke 1996)

Thang điểm Likert `1 – 5` cho từng câu: `1 = Hoàn toàn không đồng ý`, `2 = Không đồng ý`, `3 = Trung lập`, `4 = Đồng ý`, `5 = Hoàn toàn đồng ý`.

| Câu | Nội dung tiếng Việt | Nguyên bản tiếng Anh (Brooke 1996) | Loại |
|---:|---|---|---|
| **Q1** | Tôi nghĩ rằng tôi sẽ muốn sử dụng hệ thống này thường xuyên. | *I think that I would like to use this system frequently.* | Lẻ (`x - 1`) |
| **Q2** | Tôi thấy hệ thống phức tạp một cách không cần thiết. | *I found the system unnecessarily complex.* | Chẵn (`5 - x`) |
| **Q3** | Tôi thấy hệ thống dễ sử dụng. | *I thought the system was easy to use.* | Lẻ (`x - 1`) |
| **Q4** | Tôi nghĩ rằng tôi sẽ cần sự hỗ trợ của người có kiến thức kỹ thuật để sử dụng hệ thống này. | *I think that I would need the support of a technical person to be able to use this system.* | Chẵn (`5 - x`) |
| **Q5** | Tôi thấy các chức năng trong hệ thống được tích hợp tốt với nhau. | *I found the various functions in this system were well integrated.* | Lẻ (`x - 1`) |
| **Q6** | Tôi thấy hệ thống có quá nhiều điểm thiếu nhất quán. | *I thought there was too much inconsistency in this system.* | Chẵn (`5 - x`) |
| **Q7** | Tôi hình dung đa số người dùng sẽ học cách sử dụng hệ thống này rất nhanh. | *I would imagine that most people would learn to use this system very quickly.* | Lẻ (`x - 1`) |
| **Q8** | Tôi thấy hệ thống rất rườm rà/khó chịu khi sử dụng. | *I found the system very cumbersome to use.* | Chẵn (`5 - x`) |
| **Q9** | Tôi cảm thấy rất tự tin khi sử dụng hệ thống này. | *I felt very confident using the system.* | Lẻ (`x - 1`) |
| **Q10** | Tôi cần phải học rất nhiều thứ trước khi có thể bắt đầu sử dụng hệ thống này. | *I needed to learn a lot of things before I could get going with this system.* | Chẵn (`5 - x`) |

### Công thức tính điểm SUS chuẩn (thang `0 – 100`)

$$
\text{SUS} = 2.5 \times \left[ \sum_{i \in \{1,3,5,7,9\}} (Q_i - 1) + \sum_{j \in \{2,4,6,8,10\}} (5 - Q_j) \right]
$$

Công thức Excel tương ứng (khi `Q1..Q10` nằm ở cột `B..K`, hàng `r`):
```excel
=IF(COUNT(B2:K2)=10, 2.5*((B2-1)+(5-C2)+(D2-1)+(5-E2)+(F2-1)+(5-G2)+(H2-1)+(5-I2)+(J2-1)+(5-K2)), "")
```

## 2. Hai câu hỏi chuyên biệt về thuật toán gợi ý phim (Likert `1 – 5`)

| Mã | Câu hỏi | Mục tiêu nội bộ (`FIN-03`) |
|---|---|---|
| **`Q-REL`** (`M08.05`) | *"Các bộ phim được gợi ý phù hợp với sở thích tôi đã đánh giá."* | Trung bình `>= 3.5 / 5.0` (mục tiêu `>= 4.0`) |
| **`Q-EXP`** (`M08.06`) | *"Phần giải thích giúp tôi hiểu rõ vì sao bộ phim đó được gợi ý cho tôi."* | Trung bình `>= 3.6 / 5.0` (mục tiêu `>= 4.1`) |

## 3. Ba câu hỏi mở thu thập phản hồi định tính

1. **`QF-1` (Điểm thích nhất)**: Điều gì bạn thấy thuận tiện hoặc hữu ích nhất khi dùng MovSug?
2. **`QF-2` (Điểm gây bối rối / lỗi)**: Trong 5 tác vụ vừa làm, bước nào khiến bạn chậm lại, khó hiểu hoặc gặp lỗi nhất?
3. **`QF-3` (Đề xuất cải tiến)**: Nếu thay đổi một điều để trải nghiệm chọn phim tốt hơn, bạn muốn chúng tôi cải tiến điều gì?
