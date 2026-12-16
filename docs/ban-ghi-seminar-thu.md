[00:00] Đó, đây là client nè. Được chưa? Rồi, bây giờ thầy hỏi tụi em nè. Bây giờ trong cái trường hợp á, mạng server này á, ổ cứng của nó nè, nó có 2, 3 cái ổ cứng thôi. Bây giờ ổ cứng này full này làm cái gì bây giờ?
[00:15] Gắn thêm ổ cứng vào.
[00:17] Gắn thêm ổ cứng vào. Bây giờ hết slot là làm sao giờ?
[00:20] Bí.
[00:23] Hết slot là bí, đúng không? Thì nó mới cần một cái hệ thống.
[00:28] Hệ thống này nó có cả hàng trăm cái ổ cứng. Ha, một, một. Thằng này là lên tới 48 ổ, nó còn stack lên nhiều cái nữa, 48 ổ, thầy lên tới vài trăm ổ cứng. Thì khi mà làm vài trăm ổ cứng như vậy thì thằng này nó, nó mới tạo ra một cái logical volume. Hiểu cái thầy không? Nó mới tạo ra một cái log... Ở đây nha, tụi em cứ hình dung nha, nó có hàng loạt các ổ cứng như vầy, cái nó rút cái ổ cứng này lại, sau đó rồi nó mới tạo ra một cái logical volume ở đây. Cái logical volume ở đây thầy để là 5T. Hiểu chưa? 5T.
[01:05] Thì 5T đó, đó, làm sao con server này nó sử dụng được? Thì thầy mới gắn cái thằng này nè vào cái thằng này nè. Hiểu chưa? Bằng giao thức là FC hoặc là IKJ. Đó là cái thầy từng nói đó. FC và IKJ. Thì khi đó nó sẽ map 5T này lên đây thành một cái ổ.
[01:30] À, à, ba, ba ổ cứng vật lý. Nó tạo thành một cái logical volume thứ nhất. Được chưa? Là 1T. Trong cái logical volume này, nó tạo cái folder để lưu file. Hiểu tới đây chưa? Rồi sau đó em map 5T này lên đây, nó có một cái logical volume thứ hai là 5T. Tụi em tạo cái quái quỷ folder gì trong đây cũng được. Hiểu chưa? Thì cái này nó gọi là block.
[01:56] Hiểu chưa? Cái này nó gọi là mức file.
[02:01] Hiểu chưa? Rồi, bây giờ trường hợp khác, tới, tới là, là thằng này là client. Client là user. Còn thằng SQ á là object, cái đối tượng mà lưu trữ dữ liệu. Thằng file và thằng object nó giống nhau. Thằng file nó same với thằng object.
[02:25] Thằng object lưu được cái gì, thằng file lưu được cái đó. Hiểu không? Cũng lưu cái gì, lưu file hình ảnh gì đó. Nhưng mà thằng này nó khác thằng này ở chỗ nào? Nó khác ở cái chỗ, cái thứ nhất á, là thằng này giữa là client, thằng này là dạng client với server. Đúng không? Thằng này là gì? Giữa app với server. App là app, client á, nó không tương tác trực tiếp với user của mình. Hiểu chưa? Rồi, thằng này á là cái cơ chế là nó lưu dữ liệu á, nó khác với thằng này. Thằng, thằng này là client server, thằng này là app server. Thằng này á là gọi là nó thuần túy là nó store.
[03:13] Thuần túy là nó store. Còn thằng này làm sao? Ngoài cái việc là nó store, nó còn mang tính chất là management.
[03:22] Management là gì? Như bạn nãy bạn nói á, là trước khi mà lưu dữ liệu xuống, nó extract thông tin ra. Nó gọi là metadata của cái file. Metadata này nó lưu cái tên file, hiểu không? Lưu kích cỡ file, lưu loại file, vân vân. Thì khi mà em thực hiện cái việc mà em search á, nó sẽ nhanh hơn. Em search cái tên file vô đây, nhảy lên lấy metadata ra, móc ra. Đúng không? Và cái file này được cắt, được lưu ở đâu? Nó sẽ biết hết. Hiểu chưa? Thì đó là cái điểm của khác. Hai, ba cái điểm khác cơ bản của thằng object storage nó là như vậy. Thằng object storage này tụi em có thể tạo ra hàng trăm terabyte. Ha, và tụi em search trên đây.
[04:11] Nhưng mà cái con server á, mà em lưu khoảng 5 terabyte á, 1 terabyte thôi, khỏi cần. 500 GB thôi.
[04:21] 500 GB, nhưng mà trong đó tụi em cứ để file, file Word, file Excel, Word, Excel. Em search hơi treo máy tụi em luôn.
[04:27] Ừ.
[04:28] Em hiểu không? Em search hơi treo máy tụi em luôn. Tại vì thằng này nó chỉ thuần túy là cái, cái kiến trúc này là kiến trúc cũ rồi. Em hiểu không? Nhưng mà vẫn ứng dụng, tại vì nó còn thằng này. Hiểu không? Còn kiến trúc mới, hồi xưa á, là ứng dụng của chúng ta lưu file thì cũng lưu file trên file server luôn. Nhưng mà sự ứng dụng của chúng ta rất là simple. Hiểu không? Nó không cần dữ liệu nhiều. Nhưng bây giờ dữ liệu của ứng dụng nè, ví dụ như thầy nói với tụi em cái thằng, thằng Facebook đi, làm sao mà tính theo T được? Tính theo P file luôn đó chứ, làm sao T được? Đúng không? Thì không thể nào sử dụng cái cơ chế này được.
[05:03] Cái thằng SAP là nó hỗ trợ cả thằng này, xin lỗi, cả thằng này, SMB, cả IKJ. À, thằng này á, thì nó có một con server ở đây. Đúng không? Cài dịch vụ object storage lên đây. Và thằng app nó sẽ truy cập tới thằng này thông qua giao thức SQ. Hiểu chưa? Thì cái slide của bạn á, thầy sẽ trình bày ra cái này, tụi em phải có một cái hướng approach như vậy để cho các bạn hiểu, understand được các bạn của tụi cô. Rồi sau đó em mới nói là, à, ok, con SAP của tôi đây. Nó vừa có block, nó rest, nó vừa có SMB, nó vừa có SQ. Đinh rồi, khỏi cần phải vẽ cái kia ra nhiều làm gì. Hiểu không? Mấy bạn đâu có làm đâu, mấy bạn cần nhiều lắm. Ok, rồi tiếp đi. Hiểu chưa?
[05:50] Thầy giải thích như vậy. Tại vì thầy không giải thích thì tụi em không hiểu, không hiểu cái mất cân bằng là cái chỗ đó luôn. Thầy giải thích rồi, quý vị thầy cùng thử lại nha. Mình sẽ phải đi nhanh chứ, thầy không đi được đi lại cái này đâu.
[06:02] Xem nó khác không thầy?
[06:05] Cái gì?
[06:06] Xem nó khác thì mình đi tiếp đi.
[06:08] Tiếp đi.
[06:09] Rồi, thấy gì?
[06:16] Rồi, thấy gì? Thầy giải thích rồi. Thế nào là block, thế nào là file rồi. Rồi, tiếp tục đi. Rồi, cái này là cái hình tụi em, đúng không? Rồi, nói sơ sơ qua cái hình này, nói tổng quan ra cho các bạn thôi.
[06:27] Thì như, như, như mấy bạn thấy thầy nói á, thì cái loại SAP của mình, nó giống như một cái.
[06:34] Nói chung cái loại SAP của mình. Thì đây, mọi người rồi thì nó giống như là nó tạo ra cái giao diện dashboard cho mọi người thực hiện, để tìm quét đồ thôi. Còn cái mod này nè, thì nó giống như là cái giữ cái bản đồ, nó như là nó cho mình biết là những cái, cái lưu trữ của mình á, những cái mà file hay là những cái kiểu lưu trữ của mình nó lưu trữ như thế nào, nó giữ ở đâu, thì cái này nó sẽ truy xuất ở đây.
[06:56] Còn RVD, KRVD nó là radio block device, có nghĩa là mình thao tác, mình, nó là cái kiểu để lưu block, đó là mình, cái phần này nó không có qua cái gateway nào hết, tức là nó làm việc trực tiếp với cái ổ cứng ở dưới luôn. Theo là client S3, thì nó là, S3 nó là cái kiểu mà object hồi nãy mình, thầy với mình nói đó. Còn client nó chính là cái người dùng, họ sử dụng cái object kiểu này.
[07:19] Thì, đó, thì nó sẽ qua một cái cổng, cái gateway, đó là RGX gateway, hay gọi là S3 API, để nó lưu dữ liệu xuống dưới OST. Tiếp theo là SMB client, đó là cái kiểu dạng file, file hồi nãy thầy nói. Thì, thì file khi mà nó được lưu á, thì nó, nó qua cái giao thức là S3. Thì SMB nó sẽ đi qua một cái cổng là CFS, thì nó sẽ xử lý, nó là giống như là cái, cái dữ liệu đó, nó sẽ gộp theo một cái là một cái dữ liệu, tức là cái metadata. Dữ liệu thiệt á, thì nó lưu xuống ổ đĩa, còn metadata do cái thằng MDS này quản lý, để khi mà mình có vấn đề mình truy xuất á, thì nó hiện ra, thì mình sẽ truy xuất nó nhanh và đơn giản hơn.
[07:58] Tổng quan kiến trúc chỉ có vậy thôi.
[08:01] Cái này hả?
[08:02] Cái này hả?
[08:03] Triển khai tới đâu rồi?
[08:04] Hả?
[08:05] Triển khai tới đâu rồi?
[08:05] Em làm xong hết rồi.
[08:07] Mấy đâu rồi? Demo đi.
[08:08] Demo rồi.
[08:09] Ừ, demo được không?
[08:10] Được. Em có quay cái video rồi.
[08:13] Demo online được rồi.
[08:14] Demo online hả?
[08:15] Hay demo online vậy thầy?
[08:17] Dạ.
[08:18] Thôi mình mở video lên cho mọi người xem thử coi. How many USK? Cho xem USK.
[08:23] Có 6 USK nè.
[08:24] 6 USK.
[08:28] Ủa, sao trên này không có vậy?
[08:29] Không, này là cái video.
[08:32] Cái USK đầu tiên đó là gì?
[08:35] Nó qua.
[08:36] Thì đó chính là mình chia sẻ FP, SMB trên SS, có nghĩa là khi mà client á, họ.
[08:47] Họ gửi file.
[08:48] Thầy Dũng nói được không?
[08:49] Được.
[08:49] Giúp tôi cái này.
[08:52] Dũng nói tốt lắm.
[08:53] Thì UK1 thì ý tưởng nó sẽ là trong một công ty, nhân viên đó muốn sử dụng ổ đĩa chung, ví dụ như là ổ đĩa Z thì mới chung. Thì mục tiêu của giống như này là cái thư mục chia sẻ, từ đó cho cái cái đường Z đó.
[09:12] Đúng, hiểu ý của tôi á.
[09:12] Cái thư mục Z đó. Thì cái đường xin file đó sẽ là SMB client, sẽ đóng cái chỗ ghi trong công ty.
[09:19] SMB client.
[09:19] Khi mà nhân viên.
[09:20] SMB client đó là cái gì? Một máy tính hả? Hay là cái gì?
[09:24] Một.
[09:26] Một cái máy thôi.
[09:27] Một máy user thôi.
[09:28] Ờ, một máy user.
[09:29] Rồi, tiếp tục. Gửi dữ liệu qua đến S3 qua giao thức SMB. Thì S3 nó sẽ là một cái người phiên dịch, để nó dịch cái giao thức này sang cái ngôn ngữ của SAP, là dịch từ SMB sang CFS.
[09:42] Dạ.
[09:42] CFS thì nó, thì hai thao tác giống như bạn Dũng nãy vừa nói là MDS sử dụng metadata, OST là ổ đĩa để sử dụng dữ liệu. Của nó là nó sẽ lưu thêm cái file sao trong, trên 3 máy khác nhau để hỗ trợ là.
[09:57] Ừ.
[09:58] Rồi, tiếp tục đi.
[09:58] Cơ bản thì sẽ là.
[10:01] Nè.
[10:01] Vào tiếp đi.
[10:03] Có gì vậy?
[10:05] Ừ, vào tiếp đi, vào tiếp đi.
[10:07] À. Thì cái thứ hai là sẽ là demo về cái block.
[10:11] Rồi.
[10:12] Thì em sẽ trình bày. Cái UK này em sẽ làm, nó là làm đơn giản thôi. Là một cái cụm đó thì nó sẽ cấp được một cái ổ đĩa cho một cái máy server, một máy chủ mà đang không cần ổ đĩa, không cần thêm ổ đĩa.
[10:28] Cái này nè, thầy chỉ cho tụi em. Thật sự ra tụi em, tụi em viết như vầy á, tụi em đọc có thể tụi em hiểu, nhưng mà các bạn rất là khó hiểu. Tại vì AI á là nó dùng tụi em, tụi em thinking. Tụi em phải thinking làm sao tụi em trình bày cho cái người người ta không nghiên cứu á, tụi đọc cho người ta hiểu. Ví dụ như trường hợp vừa rồi nha.
[10:48] Ừ.
[10:48] Thầy vẽ một cái máy tính.
[10:50] Ừ.
[10:50] Đúng không? Có cái gateway đúng không?
[10:52] Ừ.
[10:52] Cái thằng từ client đó, đúng không? Nó xuyên xuyên cái đường, đường dẫn SMB tới cái này để kết nối để lấy dữ liệu.
[10:57] Dạ.
[10:58] Dạ. Cái trường hợp này thì tụi em nè, thầy có một cái máy tính, cái thầy có một cái ổ cứng.
[11:02] Dạ.
[11:03] Hiểu không?
[11:03] Dạ hiểu.
[11:04] Cái đây thầy làm á, thầy vẽ một cái đường đứng tên thầy map cái ổ cứng lên.
[11:06] Ừ.
[11:07] Hiểu không?
[11:07] Dạ hiểu.
[11:08] Thì cái đó là cái mà người ta nhìn vào nó đập vào mắt người ta, là cái đó là cái người ta hiểu. Còn ví dụ như tụi em ghi nha, RBD cộng KRBD. Như vậy thầy hỏi RBD cộng KRBD đó là cái gì?
[11:20] Nó là random block. KRBD là cái kernel.
[11:24] Cái KRBD đó là cái driver trong cái Kali?
[11:27] Ờ, driver trong một cái Kali. Driver trong một Kali kernel, sau đó kết nối với RBD. Kết nối thông qua giao thức RBD để kết nối xuống.
[11:36] Ừ.
[11:37] Chắc không? Hay là nó phải đi thông qua đường IP?
[11:40] Không, xuống dưới luôn à?
[11:41] Tụi em phải có cái IP của thằng, thằng SAP chứ. Tụi em phải thông qua cái IP của thằng SAP, nó phải, nó phải chia sẻ qua cái, cái, cái, cái, cái IP chứ đúng không? Có làm được đâu? Có nhìn thấy cái đó không?
[11:51] Cái gì?
[11:53] Ừ, nó phải kết nối qua IP chứ. Thì có hai cái phương thức để tụi em map cái block lên thôi. Đó là SC và IP thôi. Thì thầy chưa biết cái thằng này tụi em đang dùng thầy gì nè.
[12:03] Ừ.
[12:04] SC hay là IP nè?
[12:06] Ừ, chưa biết luôn. Hỏng rồi.
[12:11] Cấp ổ cứng cái khối RDD nhánh. Ok, thôi lách đi.
[12:18] Rồi.
[12:18] Qua luôn.
[12:21] Rồi.
[12:22] Thì UK3 là về object. Thì cái ứng dụng chính là.
[12:27] Object là cái gì?
[12:29] Một cái cổng SAP.
[12:31] Cổng kỹ luôn.
[12:32] Rồi cái quay mà nó có thể sử dụng được.
[12:33] Tôi hỏi về cái block, tôi hỏi ba lần luôn.
[12:35] Nhưng mà.
[12:36] Tôi không biết là nó, nó.
[12:37] Nó chỉ nói là cái ổ đĩa ẩn.
[12:39] Nó chỉ nói là cái ổ đĩa ẩn.
[12:40] Nó chỉ nói là cái ổ đĩa ẩn.
[12:42] Nó chỉ nói là cái ổ cứng của kernel.
[12:43] Là công cụ của nó.
[12:45] Là công cụ của Amazon.
[12:48] Rồi clone là một cái.
[12:50] Đồng bộ, đồng bộ.
[12:51] Để đồng bộ file, đồng bộ dữ liệu mà nhiều người người ta cũng hay dùng á. Và clone là với để tải một, một cái lệnh để tải file đơn giản, có sử dụng.
[13:04] Qua mạng.
[13:04] Ký, ký để cái resign URL này ký, rồi nó phục vụ cho một cái tình huống là mình muốn gửi cái đường link này cho người ngoài công ty để người ta tải về. Thì cái resign URL này nó sẽ thực hiện là.
[13:22] Cái đường link đó.
[13:25] Cái đường link đó mình gửi cho người ta nếu mà trong khoảng thời gian là đọc được 60 giây. Trong thời gian đó người ta tải thì.
[13:30] Mấy cái này thầy không trình bày đâu, thầy trình bày mấy cái này đâu. Mấy cái này là liên quan tới technique tụi em làm. Thôi. Còn cái việc mà trình bày á, thì mình chỉ cần trình bày cho các bạn người ta hiểu là cái phương thức nó như thế nào thôi.
[13:40] Ừ.
[13:41] Em hiểu không? Ví dụ như là resign URL này nọ, tụi em resign lại cái URL.
[13:45] Chỗ này không biết mà.
[13:46] Đó là một cái cơ chế rồi.
[13:48] Cái này em biết học.
[13:49] Ok, lách đi.
[13:50] Cơ chế nó nói đơn giản thôi.
[13:51] UK4 này là chỉ là phân quyền thôi, thì là.
[13:57] Ừ, nó có bao nhiêu quyền ở trên đây?
[14:00] Thì chỉ, chỉ mới làm sơ sơ là chỉ có một cái user là.
[14:05] Không, không, ý tôi là khi mà tụi em nói tới cái phần phân quyền á, là cái cơ chế phân quyền của cái hệ thống này.
[14:11] Ờ.
[14:12] Thì hiện tại nó đang có bao nhiêu drone và bao nhiêu permission.
[14:15] À.
[14:15] Anh phải nói cái cơ chế trước, để cho người ta hình dung ra là cái hệ thống của tụi em nó đang là như vậy.
[14:23] Ừ.
[14:23] Sau đó rồi cái này của em là một cái use case, à, tôi chỉ cần phân quyền đọc, phân quyền ghi thôi, hiểu không?
[14:28] Ừ, ừ.
[14:28] Nó phải đi từ một cái cơ chế, ví dụ em muốn trình bày cái phần phân quyền này thì trước đó cái slide của tụi em nó sẽ có một cái phần này rõ ràng. À, thằng này nó theo cái cơ chế là role batch.
[14:36] Ừ.
[14:37] Trong role batch đó nó có N cái quyền, N quyền này nó có ý nghĩa là ý này hay là. Tôi tạo ra một cái role, cái role này tôi assign cái quyền IP này vào, sau đó rồi tôi cho user này vào cái role này.
[14:47] Đúng rồi.
[14:48] Em hiểu không?
[14:49] Dạ hiểu.
[14:49] Em phải trình bày như vậy. Chứ bây giờ nếu như mà tụi em chỉ trình bày là liệt kê đọc ghi file mới, thì các bạn trong lớp và thầy hiểu tính năng của thằng này chỉ có bao nhiêu đây thôi.
[14:59] Ờ.
[14:59] Và thầy sẽ không biết là nó có khả năng chia sẻ tới cái mức độ như thế nào.
[15:04] Dạ.
[15:06] Nó phân biệt tới mức độ thế nào.
[15:07] Dạ.
[15:08] Ok, like this.
[15:09] Dạ.
[15:10] Làm chưa kỹ lắm. Nhưng mà thầy muốn coi là có bao nhiêu quyền trong đó.
[15:13] Ok, thầy note rồi, ok. Xong, lách đi.
[15:16] Limiting đúng không? Ok, set rule. Rồi, l
[15:22] ách đi.
[15:23] Hết thầy.
[15:24] Ok, tụi em làm cũng khá tốt nhưng mà cái cách trình bày chưa được tốt lắm nha. Về nhà sửa lại cái cách trình bày. Tụi em phải hình dung tụi em đang trình bày cho các bạn ở bên dưới là các bạn không nghiên cứu cái đề bài gửi tụi em. Làm sao các bạn hiểu được. Hiểu không? Đó mới là cái phần quan trọng. Tụi em đừng có print hết tất cả những cái mà mình đang search này nọ rồi cái đâu là cái chỗ nào nó ghi chat nó ghi tụi em copy tụi em paste vô để tụi em làm tụi em báo cáo như vậy. Bản thân tụi em thầy mà hỏi sâu vô cái đó tụi em chưa chắc tụi em trả lời được.
[15:50] Dạ đúng rồi.
[15:51] Nên mình, mình làm bằng ngôn ngữ simple để cho người ta hiểu ha.
[15:54] Dạ.
[15:54] Ok, rồi thank you.
[16:00] Dễ ghê chứ.
[16:02] Cấu trúc là xong rồi.
[16:04] Ok, ok, ok.
[16:05] Trình bày lại.
[16:13] Bị say tôi.
[16:14] Gì kéo theo nhau á.
[16:19] Đã quá, đã quá.
[16:25] Chịu nổi tới. Phải làm xong đâu mà cứ hỏi xong rồi. Phải làm xong mà. Nãy tụi em có hỏi là làm xong chưa.
[16:34] Ok.
[16:35] Có hiểu đâu.
[16:37] Trời ơi. Nhưng mà thầy thấy nó xong là thầy đánh giá cao rồi.
[16:40] Hay là mình đánh giá cao.
[16:42] Chứ là thầy đang vô cảm giác là thầy đang nghĩ là vấn đề ăn nói không.
[16:45] Thầy đang nghĩ về vấn đề ăn nói.
[16:49] Coi lại.
