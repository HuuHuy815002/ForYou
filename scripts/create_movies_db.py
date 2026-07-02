import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "movies.db"


def movie(title, original, director, year, genres, moods, tags, description):
    return (title, original, director, year, genres, moods, tags, description, "")


MOVIES = [
    movie("Ponyo", "Ponyo on the Cliff by the Sea", "Hayao Miyazaki", 2008, "anime, hoạt hình, gia đình, phiêu lưu, kỳ ảo", "nhẹ nhàng, ấm áp, vui vẻ", "biển, trẻ em, phép thuật, dễ thương, ghibli", "Một phim trong trẻo về cô bé cá muốn thành người. Hợp khi bạn cần cảm giác dễ chịu và chữa lành."),
    movie("Dịch vụ chuyển phát Kiki", "Kiki's Delivery Service", "Hayao Miyazaki", 1989, "anime, hoạt hình, gia đình, phiêu lưu, kỳ ảo", "nhẹ nhàng, ấm áp", "phù thủy, trưởng thành, thành phố, ghibli, dễ thương", "Kiki học cách tự lập ở thành phố mới. Phim nhẹ, sáng và rất hợp nếu bạn thích Ponyo."),
    movie("Hàng xóm của tôi là Totoro", "My Neighbor Totoro", "Hayao Miyazaki", 1988, "anime, hoạt hình, gia đình, kỳ ảo", "nhẹ nhàng, ấm áp", "tuổi thơ, rừng, gia đình, ghibli, dễ thương", "Một mùa hè êm dịu với Totoro và hai chị em nhỏ. Đây là phim chữa lành rất kinh điển."),
    movie("Vùng đất linh hồn", "Spirited Away", "Hayao Miyazaki", 2001, "anime, hoạt hình, phiêu lưu, kỳ ảo", "sâu lắng, kỳ bí, ấm áp", "linh hồn, trưởng thành, ghibli, phép thuật", "Chihiro lạc vào thế giới linh hồn. Phim giàu tưởng tượng, sâu hơn và bí ẩn hơn các phim Ghibli nhẹ nhàng."),
    movie("Lâu đài bay của pháp sư Howl", "Howl's Moving Castle", "Hayao Miyazaki", 2004, "anime, hoạt hình, lãng mạn, phiêu lưu, kỳ ảo", "lãng mạn, ấm áp, sâu lắng", "phép thuật, chiến tranh, tình yêu, ghibli", "Một chuyện tình kỳ ảo với lâu đài di động, phép thuật và cảm giác mộng mơ."),
    movie("Công chúa Mononoke", "Princess Mononoke", "Hayao Miyazaki", 1997, "anime, hoạt hình, phiêu lưu, kỳ ảo, hành động", "u ám, căng thẳng, sâu lắng", "rừng, chiến tranh, thần linh, bạo lực, ghibli", "Một Ghibli trưởng thành, dữ dội và u ám hơn, nói về xung đột giữa con người và thiên nhiên."),
    movie("Nausicaa của thung lũng gió", "Nausicaa of the Valley of the Wind", "Hayao Miyazaki", 1984, "anime, hoạt hình, viễn tưởng, phiêu lưu", "sâu lắng, u ám, hy vọng", "hậu tận thế, sinh thái, chiến tranh, công chúa", "Bối cảnh hậu tận thế, độc khí và chiến tranh nhưng vẫn có tinh thần nhân văn."),
    movie("Your Name", "Kimi no Na wa", "Makoto Shinkai", 2016, "anime, lãng mạn, kỳ ảo", "lãng mạn, sâu lắng, ấm áp", "hoán đổi thân xác, định mệnh, thanh xuân, bầu trời", "Một phim lãng mạn có hình ảnh đẹp, cảm xúc mạnh và dễ xem."),
    movie("Đứa con của thời tiết", "Weathering With You", "Makoto Shinkai", 2019, "anime, lãng mạn, kỳ ảo", "lãng mạn, sâu lắng, ấm áp", "mưa, thành phố, thanh xuân, bầu trời", "Một câu chuyện tình trong Tokyo mưa dai dẳng, hợp gu lãng mạn pha kỳ ảo."),
    movie("Khu vườn ngôn từ", "The Garden of Words", "Makoto Shinkai", 2013, "anime, lãng mạn, tâm lý", "nhẹ nhàng, sâu lắng, buồn", "mưa, trưởng thành, cô đơn, thành phố", "Phim ngắn, chậm và đẹp về hai con người cô đơn gặp nhau trong mùa mưa."),
    movie("5 Centimeters per Second", "5 Centimeters per Second", "Makoto Shinkai", 2007, "anime, lãng mạn, tâm lý", "buồn, sâu lắng", "xa cách, trưởng thành, thanh xuân, tiếc nuối", "Một phim buồn và lặng về khoảng cách, thời gian và những điều không giữ được."),
    movie("Cô gái vượt thời gian", "The Girl Who Leapt Through Time", "Mamoru Hosoda", 2006, "anime, phiêu lưu, lãng mạn", "vui vẻ, sâu lắng, ấm áp", "thời gian, thanh xuân, trường học, tình bạn", "Phim thanh xuân vui nhưng có dư vị tiếc nuối về thời gian."),
    movie("Wolf Children", "Wolf Children", "Mamoru Hosoda", 2012, "anime, gia đình, tâm lý", "ấm áp, sâu lắng", "mẹ con, gia đình, trưởng thành, đời thường", "Một câu chuyện cảm động về người mẹ nuôi hai đứa con đặc biệt."),
    movie("Summer Wars", "Summer Wars", "Mamoru Hosoda", 2009, "anime, gia đình, viễn tưởng, phiêu lưu", "vui vẻ, ấm áp", "mạng ảo, gia đình, mùa hè, công nghệ", "Vui, nhiều năng lượng và có màu sắc gia đình rõ rệt."),
    movie("Perfect Blue", "Perfect Blue", "Satoshi Kon", 1997, "anime, tâm lý, kinh dị, giật gân", "u ám, rùng rợn, căng thẳng", "thần tượng, ảo giác, danh tính, ám ảnh", "Một anime tâm lý đen tối về danh tính, sự nổi tiếng và ranh giới giữa thật - ảo."),
    movie("Paprika", "Paprika", "Satoshi Kon", 2006, "anime, viễn tưởng, tâm lý, giật gân", "u ám, kỳ bí, căng thẳng", "giấc mơ, ảo giác, siêu thực, tâm lý", "Một chuyến đi siêu thực vào giấc mơ, càng xem càng bất ổn và hack não."),
    movie("Millennium Actress", "Millennium Actress", "Satoshi Kon", 2001, "anime, tâm lý, lãng mạn", "sâu lắng, hoài niệm", "điện ảnh, ký ức, cuộc đời, tình yêu", "Một phim đẹp và giàu cảm xúc về ký ức, diễn xuất và hành trình đời người."),
    movie("Tokyo Godfathers", "Tokyo Godfathers", "Satoshi Kon", 2003, "anime, hài, tâm lý", "ấm áp, vui vẻ, sâu lắng", "giáng sinh, gia đình, người vô gia cư, đô thị", "Vừa hài vừa ấm, có chất đời thường và nhân văn."),
    movie("Akira", "Akira", "Katsuhiro Otomo", 1988, "anime, viễn tưởng, hành động, kinh dị", "u ám, căng thẳng, rùng rợn", "cyberpunk, bạo lực, thí nghiệm, tận thế", "Một anime cyberpunk đen tối, dữ dội và có sức ảnh hưởng lớn."),
    movie("Ghost in the Shell", "Ghost in the Shell", "Mamoru Oshii", 1995, "anime, viễn tưởng, hành động, trinh thám", "u ám, sâu lắng, căng thẳng", "cyberpunk, robot, danh tính, cảnh sát", "Phim viễn tưởng triết học về ý thức, cơ thể máy và danh tính."),
    movie("Jin-Roh: Lữ đoàn sói", "Jin-Roh: The Wolf Brigade", "Hiroyuki Okiura", 1999, "anime, hành động, tâm lý, giật gân", "u ám, căng thẳng, buồn", "chính trị, quân sự, phản địa đàng, bi kịch", "Một anime chính trị nặng không khí, lạnh và bi kịch."),
    movie("Ninja Scroll", "Ninja Scroll", "Yoshiaki Kawajiri", 1993, "anime, hành động, kỳ ảo, kinh dị", "u ám, rùng rợn, căng thẳng", "samurai, ninja, bạo lực, quỷ", "Hành động đẫm màu dark fantasy, không hợp nếu muốn phim nhẹ."),
    movie("Vampire Hunter D: Bloodlust", "Vampire Hunter D: Bloodlust", "Yoshiaki Kawajiri", 2000, "anime, kinh dị, hành động, kỳ ảo", "u ám, rùng rợn", "ma cà rồng, gothic, săn đuổi, dark fantasy", "Một anime gothic đẹp mắt, lạnh và rất hợp gu u ám."),
    movie("A Silent Voice", "A Silent Voice", "Naoko Yamada", 2016, "anime, tâm lý, lãng mạn", "sâu lắng, buồn, ấm áp", "bắt nạt, chuộc lỗi, tuổi trẻ, chữa lành", "Một phim cảm động về lỗi lầm, tổn thương và cơ hội được tha thứ."),
    movie("I Want to Eat Your Pancreas", "I Want to Eat Your Pancreas", "Shinichiro Ushijima", 2018, "anime, lãng mạn, tâm lý", "buồn, sâu lắng", "bệnh tật, thanh xuân, tình bạn, mất mát", "Một phim buồn, dễ lấy nước mắt, hợp khi muốn câu chuyện cảm xúc."),
    movie("Grave of the Fireflies", "Grave of the Fireflies", "Isao Takahata", 1988, "anime, chiến tranh, tâm lý", "u ám, buồn, sâu lắng", "chiến tranh, mất mát, anh em, bi kịch", "Một trong những anime buồn và nặng nhất về chiến tranh và trẻ em."),
    movie("Only Yesterday", "Only Yesterday", "Isao Takahata", 1991, "anime, đời thường, tâm lý", "nhẹ nhàng, sâu lắng", "ký ức, trưởng thành, nông thôn, đời thường", "Phim chậm, đời thường, hợp khi muốn suy ngẫm nhẹ."),
    movie("The Tale of the Princess Kaguya", "The Tale of the Princess Kaguya", "Isao Takahata", 2013, "anime, kỳ ảo, tâm lý", "sâu lắng, buồn", "cổ tích, gia đình, tự do, bi kịch", "Một phim đẹp như tranh thủy mặc, càng về cuối càng buồn và sâu."),
    movie("Interstellar", "Interstellar", "Christopher Nolan", 2014, "viễn tưởng, phiêu lưu, tâm lý", "sâu lắng, căng thẳng, cảm động", "không gian, gia đình, thời gian, sinh tồn", "Một hành trình vũ trụ lớn, nhiều cảm xúc và ý tưởng khoa học."),
    movie("Inception", "Inception", "Christopher Nolan", 2010, "viễn tưởng, hành động, tâm lý", "căng thẳng, hack não, kỳ bí", "giấc mơ, tiềm thức, ký ức, hành động", "Phim tốc độ cao về các tầng giấc mơ và ý tưởng được cấy vào tâm trí."),
    movie("The Dark Knight", "The Dark Knight", "Christopher Nolan", 2008, "hành động, tội phạm, tâm lý", "u ám, căng thẳng", "batman, joker, đạo đức, hỗn loạn", "Một phim siêu anh hùng nhưng có chất tội phạm u ám và căng thẳng."),
    movie("Memento", "Memento", "Christopher Nolan", 2000, "trinh thám, tâm lý, giật gân", "căng thẳng, u ám, hack não", "mất trí nhớ, trả thù, cấu trúc ngược, bí ẩn", "Phim trinh thám kể ngược, rất hợp nếu bạn thích phim hack não."),
    movie("Arrival", "Arrival", "Denis Villeneuve", 2016, "viễn tưởng, tâm lý", "sâu lắng, kỳ bí, cảm động", "ngôn ngữ, người ngoài hành tinh, thời gian, suy ngẫm", "Một phim sci-fi chậm, thông minh và giàu cảm xúc."),
    movie("Blade Runner 2049", "Blade Runner 2049", "Denis Villeneuve", 2017, "viễn tưởng, trinh thám, hành động", "u ám, sâu lắng, kỳ bí", "cyberpunk, robot, danh tính, cô đơn", "Một thế giới tương lai lạnh, đẹp và rất u ám."),
    movie("Dune", "Dune", "Denis Villeneuve", 2021, "viễn tưởng, phiêu lưu, hành động", "sâu lắng, căng thẳng, hoành tráng", "sa mạc, chính trị, tiên tri, chiến tranh", "Sử thi viễn tưởng lớn, chậm rãi và nhiều không khí."),
    movie("Prisoners", "Prisoners", "Denis Villeneuve", 2013, "trinh thám, tội phạm, giật gân", "u ám, căng thẳng, rùng rợn", "mất tích, điều tra, đạo đức, tuyệt vọng", "Một phim điều tra nặng nề, tối màu và nghẹt thở."),
    movie("Se7en", "Se7en", "David Fincher", 1995, "tội phạm, trinh thám, giật gân", "u ám, rùng rợn, căng thẳng", "sát nhân, bảy tội lỗi, điều tra, mưa", "Phim tội phạm cực u ám, hợp nếu bạn muốn cảm giác đen tối thật sự."),
    movie("Zodiac", "Zodiac", "David Fincher", 2007, "tội phạm, trinh thám, tâm lý", "u ám, căng thẳng, sâu lắng", "sát nhân hàng loạt, điều tra, ám ảnh, báo chí", "Một phim điều tra chậm mà cuốn, có cảm giác ám ảnh kéo dài."),
    movie("Fight Club", "Fight Club", "David Fincher", 1999, "tâm lý, giật gân", "u ám, nổi loạn, hack não", "bản ngã, tiêu dùng, bạo lực, twist", "Phim tâm lý nổi loạn, đen tối và nhiều cú lật nhận thức."),
    movie("Gone Girl", "Gone Girl", "David Fincher", 2014, "tâm lý, tội phạm, giật gân", "u ám, căng thẳng, kỳ bí", "hôn nhân, truyền thông, mất tích, thao túng", "Một thriller lạnh, sắc và nhiều lớp về hôn nhân và hình ảnh công chúng."),
    movie("The Girl with the Dragon Tattoo", "The Girl with the Dragon Tattoo", "David Fincher", 2011, "trinh thám, tội phạm, giật gân", "u ám, rùng rợn, căng thẳng", "điều tra, gia tộc, hacker, bạo lực", "Một phim điều tra đen tối, gai góc và không dễ chịu."),
    movie("The Shining", "The Shining", "Stanley Kubrick", 1980, "kinh dị, tâm lý", "u ám, rùng rợn, căng thẳng", "khách sạn, cô lập, điên loạn, ám ảnh", "Kinh dị tâm lý kinh điển với bầu không khí lạnh và bất ổn."),
    movie("A Clockwork Orange", "A Clockwork Orange", "Stanley Kubrick", 1971, "tội phạm, tâm lý, viễn tưởng", "u ám, rùng rợn, châm biếm", "bạo lực, kiểm soát, xã hội, phản địa đàng", "Một phim khó xem, châm biếm và rất đen tối về bạo lực và tự do."),
    movie("Parasite", "Parasite", "Bong Joon-ho", 2019, "tâm lý, tội phạm, hài đen", "u ám, căng thẳng, châm biếm", "giai cấp, gia đình, lừa đảo, bí mật", "Phim chuyển từ hài đen sang nghẹt thở, rất mạnh về chủ đề giai cấp."),
    movie("Memories of Murder", "Memories of Murder", "Bong Joon-ho", 2003, "tội phạm, trinh thám, tâm lý", "u ám, căng thẳng, sâu lắng", "sát nhân, điều tra, nông thôn, bất lực", "Một phim điều tra Hàn Quốc vừa buồn vừa ám ảnh."),
    movie("Mother", "Mother", "Bong Joon-ho", 2009, "tội phạm, tâm lý, trinh thám", "u ám, căng thẳng", "mẹ con, án mạng, điều tra, tuyệt vọng", "Một phim tối màu về tình mẫu tử và sự thật khó chịu."),
    movie("Oldboy", "Oldboy", "Park Chan-wook", 2003, "tội phạm, hành động, giật gân", "u ám, căng thẳng, rùng rợn", "trả thù, bí mật, bạo lực, twist", "Phim trả thù Hàn Quốc dữ dội, tối và có cú twist nặng."),
    movie("The Handmaiden", "The Handmaiden", "Park Chan-wook", 2016, "tâm lý, lãng mạn, giật gân", "u ám, căng thẳng, quyến rũ", "lừa đảo, tình yêu, bí mật, gothic", "Một phim đẹp, nhiều lớp lừa đảo và có không khí gothic."),
    movie("Decision to Leave", "Decision to Leave", "Park Chan-wook", 2022, "trinh thám, lãng mạn, tâm lý", "sâu lắng, kỳ bí, buồn", "điều tra, tình yêu, ám ảnh, núi biển", "Một phim điều tra pha lãng mạn rất tinh tế và buồn."),
    movie("Hereditary", "Hereditary", "Ari Aster", 2018, "kinh dị, tâm lý", "u ám, rùng rợn, căng thẳng", "gia đình, giáo phái, di truyền, sang chấn", "Kinh dị gia đình nặng, u ám và ám ảnh."),
    movie("Midsommar", "Midsommar", "Ari Aster", 2019, "kinh dị, tâm lý", "rùng rợn, u ám, kỳ dị", "giáo phái, chia tay, nghi lễ, ban ngày", "Kinh dị ban ngày nhưng rất bất an, đẹp mà khó chịu."),
    movie("The Witch", "The Witch", "Robert Eggers", 2015, "kinh dị, tâm lý, kỳ ảo", "u ám, rùng rợn, căng thẳng", "phù thủy, tôn giáo, gia đình, rừng", "Một phim kinh dị dân gian chậm, nặng không khí và rất tối."),
    movie("The Lighthouse", "The Lighthouse", "Robert Eggers", 2019, "tâm lý, kinh dị", "u ám, rùng rợn, kỳ dị", "cô lập, điên loạn, biển, trắng đen", "Hai người đàn ông mắc kẹt trong ngọn hải đăng, càng lúc càng điên và kỳ quái."),
    movie("Get Out", "Get Out", "Jordan Peele", 2017, "kinh dị, giật gân, tâm lý", "căng thẳng, u ám, châm biếm", "phân biệt chủng tộc, gia đình, bí mật, thôi miên", "Một thriller thông minh, căng và có lớp xã hội rõ."),
    movie("Nope", "Nope", "Jordan Peele", 2022, "kinh dị, viễn tưởng, giật gân", "kỳ bí, căng thẳng, u ám", "ufo, điện ảnh, nông trại, cảnh tượng", "Kinh dị viễn tưởng bí ẩn, hợp nếu muốn phim lạ và nhiều biểu tượng."),
    movie("La La Land", "La La Land", "Damien Chazelle", 2016, "lãng mạn, âm nhạc, tâm lý", "lãng mạn, ấm áp, buồn", "ước mơ, âm nhạc, tình yêu, hollywood", "Lãng mạn, đẹp và có chút tiếc nuối về tình yêu và hoài bão."),
    movie("Whiplash", "Whiplash", "Damien Chazelle", 2014, "tâm lý, âm nhạc", "căng thẳng, ám ảnh", "jazz, tham vọng, thầy trò, luyện tập", "Không u ám kiểu kinh dị, nhưng cực căng về tham vọng và áp lực."),
    movie("Amelie", "Amelie", "Jean-Pierre Jeunet", 2001, "lãng mạn, hài, đời thường", "nhẹ nhàng, vui vẻ, ấm áp", "paris, cô gái, tử tế, tưởng tượng", "Một phim Pháp đáng yêu, màu sắc và rất hợp khi muốn nhẹ lòng."),
    movie("The Grand Budapest Hotel", "The Grand Budapest Hotel", "Wes Anderson", 2014, "hài, phiêu lưu", "vui vẻ, ấm áp, kỳ quặc", "khách sạn, trộm tranh, phong cách, châu âu", "Nhanh, duyên và rất đẹp về mặt hình ảnh."),
    movie("Moonrise Kingdom", "Moonrise Kingdom", "Wes Anderson", 2012, "hài, lãng mạn, phiêu lưu", "nhẹ nhàng, vui vẻ, ấm áp", "tuổi thơ, bỏ trốn, tình đầu, đảo", "Một phim nhỏ xinh về tình đầu và tuổi thơ."),
    movie("The Lord of the Rings: The Fellowship of the Ring", "The Fellowship of the Ring", "Peter Jackson", 2001, "kỳ ảo, phiêu lưu, hành động", "hoành tráng, sâu lắng", "nhẫn, trung địa, tình bạn, nhiệm vụ", "Phiêu lưu kỳ ảo kinh điển, hợp gu sử thi và thế giới rộng."),
    movie("Harry Potter and the Prisoner of Azkaban", "Prisoner of Azkaban", "Alfonso Cuaron", 2004, "kỳ ảo, phiêu lưu, gia đình", "kỳ bí, ấm áp, hơi u ám", "phù thủy, trường học, bí mật, thời gian", "Phần Harry Potter có màu tối hơn, nhưng vẫn dễ xem và giàu phép thuật."),
]

MOVIES = [item for item in MOVIES if "anime" in item[4]]


def main() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DROP TABLE IF EXISTS movies")
        conn.execute(
            """
            CREATE TABLE movies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                original_title TEXT NOT NULL,
                director TEXT NOT NULL,
                year INTEGER NOT NULL,
                genres TEXT NOT NULL,
                moods TEXT NOT NULL,
                tags TEXT NOT NULL,
                description TEXT NOT NULL,
                poster TEXT NOT NULL
            )
            """
        )
        conn.executemany(
            """
            INSERT INTO movies (
                title, original_title, director, year, genres, moods, tags, description, poster
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            MOVIES,
        )
        conn.commit()

    print(f"Created {DB_PATH} with {len(MOVIES)} movies.")


if __name__ == "__main__":
    main()
