// The two languages of the interface. The texts in the code and in index.html are Indonesian; KAMUS below gives the English one for each. A text that is not in it stays Indonesian (names of places, roads, bikes).
// A text is a string, a list ['Tempat baru, {0} dari {1}', 3, 90] (the values are looked up too, so a region name in them is translated) or a function that returns the finished text.
//   t(x)              the text now. Not in code that runs every picture: use tulis, or keep the word and fetch it again in saat().
//   tulis(el, x)      writes it into an element and remembers x, so that a change of language writes it again
//   simpul(x)         the same as a text node, for elements with more in them
//   atribut(el, n, x) the same for title, aria-label, placeholder
// The fixed texts of index.html need nothing: every text node and attribute that stands in KAMUS when this module starts is remembered in the same way (white space around it does not count). Texts drawn by CSS (GAS, REM) have a rule with :lang(en) there.
const KEY = 'jalan-gunung', KAMUS = {
  // start menu
  'Pilih motor': 'Choose a motorcycle', 'Pilih jaket': 'Choose a jacket', 'Pilih warna jaket': 'Choose the jacket colour', 'Warna helm': 'Helmet colour', 'Pilih jenis bagasi': 'Choose the luggage', 'Pilih varian bagasi': 'Choose the kind of luggage',
  'Pilih boks atau tas samping': 'Choose side boxes or bags', 'Pilih mode rebah': 'Choose the lean mode', 'Pilih mutu grafik': 'Choose the graphics quality', 'Jam mundur satu jam': 'One hour back', 'Jam maju satu jam': 'One hour forward', 'Offline atau online': 'Offline or online',
  'Jaket': 'Jacket', 'Helm': 'Helmet', 'Bagasi': 'Luggage', 'Samping': 'Sides', 'Rebah': 'Lean', 'Grafik': 'Graphics', 'Cuaca': 'Weather', 'Jam': 'Time', 'Lalu lintas': 'Traffic',
  'Pelindung': 'Armoured', 'Biasa': 'Plain', 'Balap': 'Racing', 'Kulit': 'Leather', 'Tanpa': 'None', 'Boks': 'Box', 'Tas ekor': 'Tail bag', 'Polos': 'Plain', 'Pakai cover': 'With cover', 'Kain': 'Fabric',
  'Putih': 'White', 'Hitam': 'Black', 'Merah': 'Red', 'Oranye': 'Orange', 'Kuning': 'Yellow', 'Hijau': 'Green', 'Biru': 'Blue', 'Cokelat': 'Brown', 'Perak': 'Silver', 'Helm {0}': '{0} helmet',
  'Standar': 'Standard', 'Rendah': 'Low', 'Sedang': 'Medium', 'Tinggi': 'High', 'Kosong': 'None', 'Ramai': 'Busy',
  'Waktu berjalan': 'Day and night cycle', 'Kabut': 'Fog', 'Mendung': 'Cloudy', 'Cerah': 'Clear', 'Senja': 'Dusk', 'Malam': 'Night', 'Hujan': 'Rain',
  'Berangkat': 'Ride', 'Lanjut': 'Continue', 'Sirkuit': 'Circuits', 'Layar penuh': 'Full screen', 'Keluar layar penuh': 'Exit full screen', 'Kontrol': 'Controls', 'Kode sumber di GitHub': 'Source code on GitHub',
  'Motor dibantu ikut jalan dan mengerem di tikungan': 'Helps the bike follow the road and brake for bends', 'Tanpa bantuan': 'No help', 'Traktir kopi': 'Buy me a coffee', 'Suka game ini? Traktir saya kopi': 'Like this game? Buy me a coffee', 'Kirim USDC atau USDT ke alamat ini:': 'Send USDC or USDT to this address:', 'Jaringan yang didukung:': 'Supported networks:', 'Jangan kirim lewat jaringan lain: dananya bisa hilang.': 'Do not send over another network: the money can be lost.', 'Salin alamat': 'Copy the address', 'Kode QR alamat': 'QR code of the address', 'Alamat tersalin. Terima kasih!': 'Address copied. Thank you!', 'Tidak bisa menyalin. Tekan lama alamatnya untuk menyalin.': 'Could not copy. Press and hold the address to copy it.', 'Miringkan ponsel seperti setang untuk berbelok': 'Tilt the phone like a handlebar to turn', 'Belok dengan jempol kiri': 'Turn with the left thumb', 'Gyro tidak tersedia': 'Gyro not available', 'Brave memblokir sensor gerak. Setelan > Setelan situs > Sensor gerak: izinkan, lalu muat ulang': 'Brave blocks motion sensors. Settings > Site settings > Motion sensors: allow, then reload', 'Sensor gerak tidak diizinkan atau tidak ada': 'The motion sensor is not allowed or missing', 'Perangkat ini tidak memberi data kemiringan': 'This device gives no tilt data', 'Gyro, ketuk untuk menyalakan atau mematikan': 'Gyro, tap to switch on or off', 'Lihat pengendara lain di jalan, paling lama 30 menit sehari': 'See other riders on the road, up to 30 minutes a day',
  // bikes (title of the button)
  'Klasik 70-an, satu silinder': 'Seventies classic single',
  'Bebek klasik, santai dan irit': 'Classic underbone, relaxed and thrifty', 'Skuter retro, paling lincah': 'Retro scooter, the most nimble', 'Skuter listrik, senyap dan sigap': 'Electric scooter, silent and quick', 'Nyaman dan stabil': 'Comfortable and stable',
  'Tenaga cukup buat tanjakan': 'Enough power for the climbs', 'Neo retro satu silinder': 'Neo-retro single', 'Bodi MT-07': 'MT-07 body', 'Tiga silinder, lampu bulat': 'Triple with a round headlamp', 'Dua tak, enteng': 'Two-stroke, light', 'Sport 155 cc': '155 cc sport bike', 'Rebah paling dalam': 'Leans the furthest',
  'Skuter besar, halus dan irit': 'Large scooter, smooth and thrifty', 'Paling besar, tenang di jalan panjang': 'The largest, calm on long roads', 'Motor kerja, irit dan gampang': 'A working bike, thrifty and easy', 'Trail ringan, posisi duduk tinggi': 'Light trail bike, tall riding position', 'Skuter listrik kecil, paling gesit': 'Small electric scooter, the quickest to turn', 'Skuter listrik pengantar paket': 'Electric scooter for deliveries',
  'Listrik 1': 'Electric 1', 'Listrik 2': 'Electric 2', 'Listrik 3': 'Electric 3',
  // bike selection
  'Ganti motor': 'Change', 'Pilih jenis motor': 'Choose the kind of bike', 'Motor sebelumnya': 'Previous bike', 'Motor berikutnya': 'Next bike', 'Pilih motor ini': 'Take this bike', 'motor': 'bike', 'jenis': 'kind', 'Kecepatan puncak': 'Top speed', 'Tarikan': 'Acceleration', 'Kelincahan': 'Agility', 'Transmisi': 'Gearbox', 'Otomatis': 'Automatic', '{0} gigi': '{0} gears', 'Motor ini belum bisa dimuat': 'This bike cannot be loaded yet',
  'Bebek': 'Underbone', 'Skuter': 'Scooter', 'Skuter maxi': 'Maxi scooter', 'Listrik': 'Electric', 'Harian': 'Commuter', 'Klasik': 'Classic', 'Sport naked': 'Naked sport', 'Sport fairing': 'Faired sport', 'Trail': 'Trail',
  // loading, phone
  'Memanaskan mesin': 'Warming up the engine', 'Memuat…': 'Loading…', 'Gagal memuat: {0}. Jalankan lewat serve.ps1.': 'Loading failed: {0}. Start the game with serve.ps1.',
  'Putar ponsel': 'Turn your phone', 'Touring Fun dimainkan dengan layar mendatar.': 'Touring Fun is played in landscape.', 'Layar penuh mendatar': 'Full screen, landscape',
  // riding screen
  'Auto steer, klik untuk menyalakan atau mematikan': 'Auto steer, click to switch it on or off', 'Peta kecil, klik untuk membuka peta besar': 'Small map, click to open the large map', 'Peta dunia': 'World map',
  'Posisi': 'Position', 'Putaran': 'Laps', 'Waktu': 'Time', 'Terbaik': 'Best', 'Jalan': 'Road', 'Kamera': 'Camera', 'Foto': 'Photo', 'Sein kiri': 'Left turn signal', 'Sein kanan': 'Right turn signal', 'Klakson': 'Horn',
  'km/j': 'km/h', 'mdpl': 'm asl', 'U': 'N', 'Dekat {0}': 'Near {0}',
  'Tekan': 'Press', 'Ketuk': 'Tap', 'Ketuk Jalan': 'Tap Road', 'Ketuk Menu': 'Tap Menu',
  'untuk keluar ke {0}': 'to leave for {0}', 'untuk mulai balapan': 'to start a race', 'untuk kembali': 'to go back', 'untuk pindah ke Jawa, Bali, Lombok, atau sirkuit': 'to go to Java, Bali, Lombok or a circuit',
  'Pelabuhan {0}: feri ke {1}': '{0} harbour: ferry to {1}', 'Pelabuhan {0}': '{0} harbour', 'Jalan ke {0}': 'Road to {0}', 'Menyeberang ke {0}': 'Crossing to {0}', 'feri ke {0}': 'ferry to {0}', 'ke {0}': 'to {0}',
  'Selamat jalan': 'Have a good ride', 'Pindah tempat': 'New spot', 'Tempat baru, {0} dari {1}': 'New place, {0} of {1}', 'Kecebur': 'Splash', 'Kembali ke jalan': 'Back to the road', 'Auto steer ON': 'Auto steer ON',
  'Jatuh': 'Crash', 'Kena pembatas jalan': 'Hit the barrier', 'Kena pembatas tengah': 'Hit the median', 'Kena pembatas lintasan': 'Hit the track wall', 'Nabrak': 'Hit something', 'Tabrakan': 'Hit another vehicle',
  // circuits and races
  'Pilih sirkuit': 'Choose a circuit', 'Jumlah putaran': 'Number of laps', 'Jumlah lawan': 'Number of opponents', 'Tingkat lawan': 'Level of the opponents', 'Warna wearpack': 'Colour of the race suit', 'Wearpack {0}': '{0} race suit', 'Wearpack': 'Race suit',
  'Lawan': 'Opponents', 'Tingkat': 'Level', 'Mudah': 'Easy', 'Sulit': 'Hard', 'mudah': 'easy', 'sedang': 'medium', 'sulit': 'hard', 'Balapan': 'Race', 'Latihan bebas': 'Free practice', 'Kembali': 'Back', 'Balapan lagi': 'Race again', 'Menu dan peta': 'Menu and map',
  'Putaran terbaik {0}': 'Best lap {0}', 'Putaran terbaik': 'Best lap', 'Putaran terakhir': 'Last lap', '{0} putaran, {1} lawan ({2})': '{0} laps, {1} opponents ({2})', 'Jalur terpotong': 'Track cut',
  'Juara 1': 'You won', 'Posisi {0}': 'Position {0}', '{0}. Putaran terbaikmu {1}.': '{0}. Your best lap: {1}.', 'Kamu': 'You',
  // safety screen
  'Hati-hati di jalan': 'Ride safe', 'Hari apes nggak ada di kalender. Baca situasi dulu, baru bergerak.': 'Bad luck is never marked on the calendar. Read the road first, then move.',
  'Pakai helm SNI yang pas di kepala. Kencangkan tali sampai bunyi klik.': 'Wear a certified helmet that fits. Fasten the strap until it clicks.',
  'Selalu pakai jaket lengkap, ritsleting tertutup, dengan pelindung siku dan bahu.': 'Always wear a full jacket, zipped up, with elbow and shoulder protection.',
  'Sarung tangan': 'Gloves', 'Tangan refleks menahan badan saat jatuh. Lindungi telapak dan jari.': 'Your hands go out first in a fall. Protect palms and fingers.',
  'Celana dan sepatu': 'Trousers and shoes', 'Celana panjang tebal dan sepatu yang menutup mata kaki. Jangan pakai sandal.': 'Thick long trousers and shoes that cover the ankles. No sandals.',
  'Spion': 'Mirrors', 'Pasang dua dan atur sebelum jalan. Lirik spion, lalu tengok sebelum pindah jalur.': 'Fit two and set them before you ride. Check the mirror, then look over your shoulder before changing lane.',
  'Lampu sein': 'Turn signals', 'Nyalakan sebelum pindah posisi. Pastikan ada celah aman, baru bergerak.': 'Signal before you change position. Move only when there is a safe gap.',
  'Rem dan ban': 'Brakes and tyres', 'Cek rem, tekanan angin, dan alur ban sebelum berangkat.': 'Check brakes, tyre pressure and tread before you set off.',
  'Jaga jarak': 'Keep your distance', 'Sisakan minimal tiga detik dari kendaraan depan, lebih jauh saat hujan.': 'Stay at least three seconds behind the vehicle in front, more in the rain.',
  'Baca soal defensive riding ↗': 'About defensive riding (Indonesian) ↗', 'Siap, berangkat': 'Ready, let’s ride',
  // map screen
  'Pilih daerah': 'Choose a region', 'Sirkuit dan balapan': 'Circuits and races', 'Ganti motor, jaket, cuaca': 'Change bike, jacket, weather', 'Musik': 'Music', 'Suara: mati': 'Sound: off', 'Suara: nyala': 'Sound: on',
  'Pilih tempat': 'Choose a place', ', atau': ', or', 'klik': 'click', 'ketuk': 'tap', 'peta kiri untuk pindah ke jalan terdekat': 'the left map to go to the nearest road', 'Kamu di sini': 'You are here', 'Laut Jawa': 'Java Sea', 'Samudra Hindia': 'Indian Ocean',
  // travel book (buku.js)
  'Buku perjalanan': 'Travel book', 'Buku Perjalanan': 'Travel Book', 'Tempat baru: {0} dari {1} di {2}': 'New place: {0} of {1} in {2}', 'Daerah lengkap': 'Area complete', 'Cap {0} masuk buku perjalanan': 'The {0} stamp is in your travel book', 'Gelar baru': 'New title', 'Rute baru': 'New route', '{0} dari {1} terowongan dan feri': '{0} of {1} tunnels and ferries', 'Sirkuit baru': 'New circuit', 'Putaran penuh pertama di {0}': 'First full lap at {0}',
  '{0}: {1} dari {2} ditemukan': '{0}: {1} of {2} found', '{0}. {1} lagi menuju {2}': '{0}. {1} more to {2}', 'Tempat': 'Places', 'Terowongan dan feri': 'Tunnels and ferries', 'Cap daerah': 'Area stamps', 'Jarak': 'Distance', 'Belum ditemukan': 'Not found yet', 'Feri ke {0}': 'Ferry to {0}', 'Terowongan ke {0}': 'Tunnel to {0}', 'sudah dilewati': 'ridden', 'belum dilewati': 'not ridden yet', 'satu putaran penuh': 'one full lap', 'belum ada putaran penuh': 'no full lap yet',
  '{0} dari {1} tempat': '{0} of {1} places', 'Lengkap': 'Complete', 'Jarak di daerah ini: {0}': 'Distance in this area: {0}', 'Pemula': 'Beginner', 'Pelancong': 'Tourist', 'Penjelajah': 'Explorer', 'Petualang': 'Adventurer', 'Legenda Touring': 'Touring Legend',
  // online mode
  'Online tidak tersedia di versi lokal': 'Online is not available in a local copy', 'Menghubungkan…': 'Connecting…', 'Server online tidak terjangkau': 'Online server not reachable', 'Kuota server hari ini habis': 'Server limit for today reached', 'Jatah online hari ini habis': 'No online time left today', 'Muat ulang halaman untuk versi terbaru': 'Reload the page for the latest version',
  'Waktu sesi online habis': 'The online session is over', 'Terlalu lama tidak bergerak': 'Standing still for too long', 'Server mengakhiri sesi online': 'The server ended the session', 'Koneksi ke server terputus': 'Lost the connection to the server', 'Lebih dari 1 menit tidak berkendara': 'Not riding for more than 1 minute',
  'Online penuh ({0}/{1})': 'Online is full ({0}/{1})', '{0} pemain sedang main, {1} online': '{0} playing now, {1} online', 'Online, sisa {0}': 'Online, {0} left', 'Online mulai saat berkendara': 'Online starts when you ride', 'Kembali offline': 'Back offline', 'Tetap offline': 'Still offline',
  '{0} ({1} pemain online), {2}': '{0} ({1} players online), {2}', '({0} pemain online)': '({0} players online)', 'Pengendara {0}': 'Rider {0}', 'Nama pengendara': 'Rider name', 'Pengendara lain melihat nama ini saat kamu online.': 'Other riders see this name while you are online.', 'Nama acak': 'Random name', 'Batal': 'Cancel', 'Nama paling sedikit 2 huruf atau angka': 'A name needs at least 2 letters or digits',
  // photo mode
  'Mode Foto': 'Photo mode', 'Mode foto': 'Photo mode', 'Tidak bisa saat balapan': 'Not during a race', 'Jam {0}': 'Time {0}', 'Gagal menyimpan': 'Could not save', 'Tersimpan: {0}': 'Saved: {0}',
  'terbang': 'fly', 'naik, turun': 'up, down', 'cepat': 'fast', 'Geser mouse': 'Drag the mouse', 'lihat': 'look', 'atau': 'or', 'roda': 'wheel', 'zum': 'zoom', 'miring': 'tilt', 'tegak': 'level', 'atur jam': 'time of day', 'sembunyikan tulisan': 'hide the text', 'simpan gambar': 'save picture', 'kembali': 'back', 'zum, miring': 'zoom, tilt',
  'Maju': 'Forward', 'Mundur': 'Back', 'Jam −': 'Time −', 'Jam +': 'Time +', 'Sembunyikan': 'Hide', 'Simpan': 'Save',
  // music
  'Musik dari YouTube': 'Music from YouTube', 'Tempel tautan playlist atau video YouTube. Judul lagu dan tombolnya tampil di kanan layar selama berkendara.': 'Paste the link of a YouTube playlist or video. The title and its buttons show at the right of the screen while you ride.', 'Tautan YouTube': 'YouTube link',
  'Putar': 'Play', 'Sebelumnya': 'Previous', 'Jeda': 'Pause', 'Berikutnya': 'Next', 'Putar atau jeda': 'Play or pause', 'Matikan': 'Turn off', 'Tutup': 'Close', 'Acak: nyala': 'Shuffle: on', 'Acak: mati': 'Shuffle: off',
  'Saat berkendara:': 'While riding:', 'putar atau jeda': 'play or pause', 'berikutnya': 'next', 'sebelumnya': 'previous',
  'Tautan tidak dikenali. Tempel tautan playlist atau video YouTube.': 'Link not recognised. Paste the link of a YouTube playlist or video.', 'YouTube tidak bisa dihubungi. Periksa sambungan internet.': 'YouTube cannot be reached. Check the internet connection.', 'Memutar: {0}': 'Playing: {0}', 'Memutar': 'Playing', 'Musik mati': 'Music off',
  'Satu video tidak bisa diputar di sini, lanjut ke berikutnya': 'One video cannot be played here, going on to the next', 'Tautan salah.': 'Wrong link.', 'Tidak bisa diputar di luar YouTube: pemiliknya melarang, atau playlist ini pribadi.': 'Cannot be played outside YouTube: the owner does not allow it, or the playlist is private.',
  // controls page (kontrol.js)
  'Berkendara': 'Riding', 'Aksi': 'Action', 'Keyboard': 'Keyboard', 'Gamepad': 'Gamepad', 'Layar': 'Screen', 'Gas': 'Throttle', 'Rem, mundur': 'Brake, reverse', 'Lihat sekitar': 'Look around', 'Lihat belakang': 'Look back', 'Sein kiri, kanan': 'Turn signals', 'Balapan, keluar sirkuit': 'Race, leave a circuit', 'Suara': 'Sound',
  'Pindah': 'Move', 'Pilih': 'Select', 'Terbang': 'Fly', 'Naik, turun': 'Up, down', 'Lebih cepat': 'Faster', 'Lihat': 'Look', 'Zum': 'Zoom', 'Miring': 'Tilt', 'Tegak': 'Level', 'Atur jam': 'Time of day', 'Sembunyikan tulisan': 'Hide the text', 'Simpan gambar': 'Save picture',
  'Spasi': 'Space', 'Stik kiri': 'Left stick', 'Stik kanan': 'Right stick', 'Stik kanan \u2191': 'Right stick \u2191', 'Stik kanan \u2193': 'Right stick \u2193', 'kiri,': 'left,', 'kanan': 'right', 'Tipe A': 'Type A', 'Tipe B': 'Type B', 'Tipe gamepad': 'Gamepad type', 'ke bawah': 'down', 'atau stik kiri': 'or left stick', 'geser mouse': 'drag the mouse', 'atau roda': 'or wheel',
  'jempol kanan ke atas': 'right thumb up', 'jempol kanan ke bawah': 'right thumb down', 'jempol kiri, atau': 'left thumb, or', 'dan miringkan ponsel': 'and tilt the phone', 'tombol pengeras suara': 'loudspeaker button', 'dua tombol panah': 'the two arrow buttons', 'ketuk tulisannya': 'tap the message', 'geser dua jari': 'drag two fingers', 'geser satu jari': 'drag one finger', 'cubit dua jari': 'pinch', 'lalu ketuk untuk kembali': 'then tap to undo', 'atau peta kecil': 'or the small map', 'bar musik': 'music bar', 'Berikutnya, sebelumnya': 'Next, previous',
  // regions (sites.js, terrain.js)
  'Puncak dan Jakarta': 'Puncak and Jakarta', 'Subang dan Bandung': 'Subang and Bandung', 'Dieng dan Borobudur': 'Dieng and Borobudur', 'Jogja dan Parangtritis': 'Jogja and Parangtritis', 'Baluran dan Banyuwangi': 'Baluran and Banyuwangi', 'Tangerang dan Citorek': 'Tangerang and Citorek',
  'Sirkuit Sentul': 'Sentul Circuit', 'Sirkuit Gery Mang': 'Gery Mang Circuit', 'Sirkuit Mandalika': 'Mandalika Circuit', '3.965 m, 11 tikungan, lintasan cepat': '3,965 m, 11 corners, a fast track', '1.122 m, 14 tikungan, sempit dan rapat': '1,122 m, 14 corners, narrow and tight', '4.301 m, 17 tikungan, dekat laut': '4,301 m, 17 corners, by the sea',
  'Jawa Barat': 'West Java', 'Jawa Tengah': 'Central Java', 'Jawa Timur': 'East Java', 'DI Yogyakarta': 'Special Region of Yogyakarta', 'Nusa Tenggara Barat': 'West Nusa Tenggara',
  // places: main map (terrain.js)
  'Persimpangan ke pantai dan ke puncak': 'Junction to the beach and the pass',
  'Tikungan jepit beruntun': 'One hairpin after another',
  'Kopi, jagung bakar, mie rebus': 'Coffee, grilled corn, noodle soup',
  'Titik tertinggi, lurus terus ke Jakarta': 'Highest point, straight on to Jakarta',
  'Hamparan teh, boleh masuk jalan tanah': 'Tea fields, dirt tracks open to ride',
  'Lampu Bogor dan Jakarta di bawah, paling bagus malam hari': 'Lights of Bogor and Jakarta below, best at night',
  'Kelokan cepat menuju lembah': 'Fast bends down to the valley',
  'Pesisir selatan Sukabumi': 'South coast of Sukabumi',
  'Tebing di atas laut selatan': 'Cliff above the southern sea',
  'Jalan arteri di bawah tol layang': 'Main road under the elevated toll road',
  'Naik flyover ke arah utara': 'Up the flyover, northbound',
  'Bulevar palem di tepi Teluk Jakarta': 'Palm boulevard on Jakarta Bay',
  'Pagoda, lampion dan kuliner di Pecinan PIK': 'Pagoda, lanterns and food in PIK’s Chinatown',
  'Gedung tinggi dan Monas': 'High-rises and Monas',
  'Jembatan ke pulau, lapangan golf dan jalan di tepi laut': 'A bridge to the island, a golf course and a road along the sea',
  'Jalan di antara bakau, titian kayu dan menara pandang': 'A road between mangroves, a wooden boardwalk and a look-out tower',
  'Tugu 132 meter dengan lidah api berlapis emas': '132 metre monument with a gilded flame',
  'Jalan layang melingkar, keluar ke empat arah': 'Looping flyovers, exits in four directions',
  'Terowongan di samping mal': 'Underpass beside the mall',
  'Jalan layang dengan dua putaran': 'Flyover with two loops',
  'Air mancur di tengah bundaran': 'Fountain in the roundabout',
  'Stadion utama Senayan': 'The main stadium in Senayan',
  'Isi bensin sebelum naik ke puncak': 'Fill up before the climb',
  'Air minum, camilan, toilet': 'Water, snacks, toilet',
  'Pom bensin, toilet': 'Petrol station, toilet',
  // places: Subang and Bandung
  'Kota di dataran sawah utara': 'Town on the northern rice plain',
  'Kebun teh dan air panas': 'Tea gardens and hot springs',
  'Bibir Kawah Ratu': 'Rim of the Ratu crater',
  'Sayur, susu dan ketan bakar': 'Vegetables, milk and grilled sticky rice',
  'Ikon kota Bandung': 'Landmark of Bandung',
  'Kota lama Bandung, lukisan di trotoar': 'Old Bandung, paintings on the pavement',
  'Jalan tebing menuju Sumedang': 'Cliff road to Sumedang',
  // places: Dieng and Borobudur
  'Kota di kaki Dieng': 'Town at the foot of Dieng',
  'Uap belerang di dataran Dieng': 'Sulphur steam on the Dieng plateau',
  'Candi tua di dataran tinggi': 'Ancient temples on the plateau',
  'Danau hijau di bawah hutan': 'Green lake below the forest',
  'Kebun kentang berundak': 'Terraced potato fields',
  'Teh di lereng Gunung Sindoro': 'Tea on the slopes of Mount Sindoro',
  'Di antara Sindoro dan Sumbing': 'Between Sindoro and Sumbing',
  'Candi Buddha terbesar di dunia': 'Largest Buddhist temple in the world',
  // places: Jogja and Parangtritis
  'Titik nol yang selalu ramai': 'Heart of the city, always busy',
  'Batik, becak dan angkringan': 'Batik, pedicabs and street food carts',
  'Candi Hindu terbesar di Indonesia': 'Largest Hindu temple in Indonesia',
  'Lereng selatan Gunung Merapi': 'South slope of Mount Merapi',
  'Perbukitan karst Gunungkidul': 'Karst hills of Gunungkidul',
  'Lampu Jogja dari tepi perbukitan': 'Lights of Jogja from the edge of the hills',
  'Pantai pasir gelap laut selatan': 'Dark sand beach on the southern sea',
  // places: Bromo
  'Desa suku Tengger': 'Village of the Tengger people',
  'Bibir kaldera, pintu masuk lautan pasir': 'Caldera rim, way into the sea of sand',
  'Boleh keluar jalan, awas licin': 'Off-road riding allowed, slippery',
  'Padang rumput di selatan Bromo': 'Grassland south of Bromo',
  'Simpang di bibir selatan, Semeru di kejauhan': 'Junction on the southern rim, Semeru in the distance',
  // places: Baluran and Banyuwangi
  'Ribuan lampu di tepi laut, paling bagus malam hari': 'Thousands of lights by the sea, best at night',
  'Perahu cadik di tepi jalan pantura': 'Outrigger boats beside the north coast road',
  'Kota di jalan pantura': 'Town on the north coast road',
  'Pelabuhan feri ke Lombok': 'Ferry harbour for Lombok',
  'Gerbang Batangan, awas monyet': 'Batangan gate, watch out for monkeys',
  'Padang rumput kering, boleh keluar jalan': 'Dry grassland, off-road riding allowed',
  'Pasir dan bakau di ujung savana': 'Sand and mangroves at the end of the savanna',
  'Patung Gandrung, Bali di seberang selat': 'Gandrung statue, Bali across the strait',
  'Pelabuhan feri ke Bali': 'Ferry harbour for Bali',
  'Kota di ujung timur Jawa': 'Town at the eastern tip of Java',
  'Kopi di lereng Gunung Ijen': 'Coffee on the slopes of Mount Ijen',
  'Danau asam di bibir kawah, naik dari Paltuding': 'Acid lake at the crater rim, climb from Paltuding',
  // places: Bali
  'Ujung barat Bali, pelabuhan ke Jawa': 'Western tip of Bali, harbour for Java',
  'Jalan panjang di bawah pohon hutan': 'Long road under the forest trees',
  'Pura di atas karang laut': 'Temple on a rock in the sea',
  'Pasir panjang dan papan selancar': 'Long sands and surfboards',
  'Patung raksasa di atas bukit': 'Giant statue on a hill',
  'Bibir kaldera, Gunung dan Danau Batur': 'Caldera rim, Mount and Lake Batur',
  'Desa seni di antara sawah': 'Art village among the rice fields',
  'Sawah berundak': 'Rice terraces',
  'Pura Ulun Danu': 'Ulun Danu temple',
  'Pasir hitam dan perahu lumba-lumba': 'Black sand and dolphin boats',
  // places: Lombok
  'Pasir putih, bukit kering': 'White sand, dry hills',
  'Bukit rumput di tepi laut': 'Grassy hill by the sea',
  'Rumah adat Sasak': 'Traditional Sasak houses',
  'Jalan pantai berkelok, teluk demi teluk': 'Winding coast road, bay after bay',
  'Kaki Gunung Rinjani': 'Foot of Mount Rinjani',
  // places: Bali Timur
  'Lembah sawah berundak yang tenang': 'Quiet valley of rice terraces',
  'Pura terbesar di Bali, di lereng Gunung Agung': 'Largest temple of Bali, on the slope of Mount Agung',
  'Taman air dengan kolam dan air mancur': 'Water garden with ponds and a fountain',
  'Gerbang belah dengan Gunung Agung di tengahnya': 'Split gate with Mount Agung in the middle',
  'Pasir hitam dan perahu jukung': 'Black sand and outrigger boats',
  'Pantai batu hitam di kaki Gunung Agung': 'Beach of black stones at the foot of Mount Agung',
  'Laguna teratai di tepi laut': 'Lotus lagoon by the sea',
  // places: Lawu
  'Jawa Tengah dan Jawa Timur': 'Central Java and East Java',
  'Kota sejuk di lereng barat Lawu': 'Cool hill town on the west slope of Lawu',
  'Air terjun tinggi di hutan Tawangmangu': 'Tall waterfall in the forest of Tawangmangu',
  'Gerbang pendakian di sisi Jawa Tengah': 'Trailhead on the Central Java side',
  'Gerbang pendakian di sisi Jawa Timur': 'Trailhead on the East Java side',
  'Telaga di lereng timur dengan pulau kecil': 'Lake on the east slope with a small island',
  'Candi berundak dengan gapura belah di lereng tinggi': 'Terraced temple with a split gate, high on the slope',
  'Hamparan teh dengan pandangan ke dataran Karanganyar': 'Tea slopes with a view over the plain of Karanganyar',
  'Candi seperti piramida terpancung': 'Temple like a cut-off pyramid',
  // places: Pangandaran
  'Pantai barat di leher semenanjung, perahu nelayan': 'West beach on the neck of the peninsula, fishing boats',
  'Hutan di semenanjung, rusa dan monyet': 'Forest on the peninsula, deer and monkeys',
  'Tebing hijau di atas laut, gerbang kepala hiu': 'Green cliff above the sea, a gate like a shark\'s head',
  'Teluk kecil dengan ombak tenang untuk berselancar': 'Small bay with gentle waves for surfing',
  'Pulau-pulau karang di depan pantai': 'Rocky islets off the beach',
  'Cukang Taneuh, naik perahu ke ngarai sungai hijau': 'Cukang Taneuh, by boat into the gorge of the green river',
  'Kolam sungai biru toska di hutan jati': 'Turquoise river pool in the teak forest',
  'Terowongan kereta tua jalur Banjar - Cijulang': 'Old railway tunnel on the line from Banjar to Cijulang',
  // places: Banten
  'Jalan perimeter, tempat menonton pesawat': 'Perimeter road, a spot to watch the planes',
  'Jalan beton di tepi kali': 'Concrete road along the canal',
  'Bulevar dengan deretan ruko': 'Boulevard lined with shophouses',
  'Desa di lembah sawah': 'Village in a valley of rice fields',
  'Negeri di atas awan, paling bagus pagi hari': 'Land above the clouds, best in the morning',
  'Kelokan rapat di hutan, turun ke arah Sukabumi': 'Tight bends in the forest, down towards Sukabumi',
  'Air terjun di tepi jalan': 'Waterfall beside the road',
  // places: Malang and Batu
  'Malang dan Batu': 'Malang and Batu',
  'Bianglala dan apel raksasa di kota sejuk': 'Ferris wheel and giant apple in a cool hill town',
  'Candi dan arca penjaga kerajaan lama': 'Temple and guardian statues of an old kingdom',
  'Kolam bundar teratai di depan balai kota': 'Round lotus pond before the town hall',
  'Rumah penuh warna di tepi Kali Brantas': 'Houses in every colour on the Brantas river',
  'Tirai air terjun di jurang, Semeru di belakangnya': 'A curtain of waterfalls in a gorge, Semeru behind it',
  'Pura di pulau karang, naik lewat jembatan': 'Temple on a rock islet, reached by a footbridge',
  'Air terjun di hutan pinus': 'Waterfall in a pine forest',
  'Tempat terbang di atas kota Batu': 'Paragliding launch above the town of Batu',
  // places: Merbabu and Merapi
  'Merbabu dan Merapi': 'Merbabu and Merapi',
  'Gardu pandang ke Gunung Merapi': 'Look-out to Mount Merapi',
  'Gerbang pendakian Merapi, Merbabu di seberangnya': 'Trailhead of Merapi, with Merbabu across the valley',
  'Desa di pelana antara Merapi dan Merbabu': 'Village on the saddle between Merapi and Merbabu',
  'Stasiun tua dan lokomotif uap': 'Old station and steam locomotive',
  'Kolam mata air berundak di lereng Gunung Ungaran': 'Stepped spring pools on the slope of Mount Ungaran',
  'Danau penuh perahu, dari Bukit Cinta': 'Lake full of boats, seen from Bukit Cinta',
  'Rawa Pening terlihat dari bahu gunung': 'Rawa Pening seen from the shoulder of the mountain',
  'Hutan pinus sejuk di kaki Merbabu': 'Cool pine forest at the foot of Merbabu',
  // places: Ciletuh dan Pelabuhan Ratu
  'Ciletuh dan Pelabuhan Ratu': 'Ciletuh and Pelabuhan Ratu',
  'Karang hitam berlubang mirip tungku di tepi laut': 'Black rocks by the sea, hollowed out like old stoves',
  'Pelabuhan ikan dan pantai di sudut teluk': 'Fishing harbour and beach in the corner of the bay',
  'Teluk Ciletuh dari atas bukit': 'Ciletuh bay from the top of the hill',
  'Air terjun 50 meter di dinding tebing': 'A 50 metre waterfall in the wall of cliffs',
  'Pantai lengkung di dasar amfiteater Ciletuh': 'Curved beach on the floor of the Ciletuh amphitheatre',
  'Tepi amfiteater, sawah dan laut di bawah': 'Rim of the amphitheatre, rice fields and sea below',
  'Air terjun lebar di sungai Ciletuh': 'Wide waterfall on the Ciletuh river',
  'Air panas menyembur dari dasar sungai': 'Hot water shoots up out of the river bed',
  'PASAR IKAN': 'FISH MARKET',
  // places: Pacitan
  'Pantai landai di Teluk Pacitan': 'Gentle beach on the bay of Pacitan',
  'Jalan lintas selatan di antara laut dan laguna': 'Southern coast road between the sea and a lagoon',
  'Gua batu kapur dengan stalaktit yang berbunyi seperti gong': 'Limestone cave with stalactites that ring like a gong',
  'Seruling Laut dan batu karang seperti sphinx': 'The blowhole Seruling Laut and a rock like a sphinx',
  'Naik perahu di sungai hijau di antara pohon kelapa': 'By boat on a green river between coconut palms',
  'Ombak untuk peselancar dan pulau-pulau karang': 'Waves for surfers and rocky islets',
  'Pasir putih di antara tebing karang': 'White sand between limestone cliffs',
  'Teluk Pacitan dan kotanya dari atas bukit': 'The bay and town of Pacitan from a hilltop',
  // places: Surabaya and Madura
  'Surabaya dan Madura': 'Surabaya and Madura',
  'Jembatan Suramadu': 'Suramadu Bridge',
  'Jembatan 5,4 km dari Surabaya ke Madura': 'Bridge of 5.4 km from Surabaya to Madura',
  'Monumen pertempuran 10 November 1945': 'Monument to the battle of 10 November 1945',
  'Jembatan di atas Kali Mas, gerbang Kota Lama': 'Bridge over the Kali Mas, gateway to the old town',
  'Tambang kapur putih dengan kolam biru': 'White limestone quarry with a blue pool',
  'Mercusuar Sembilangan': 'Sembilangan Lighthouse',
  'Menara besi putih dari zaman Belanda': 'White iron tower from the Dutch era',
  'Alun-alun Bangkalan': 'Bangkalan Town Square',
  'Pusat kota di Madura Barat': 'Centre of the town in the west of Madura',
  'Pantai Siring Kemuning': 'Siring Kemuning Beach',
  'Pasir di pantai utara, perahu nelayan Tanjung Bumi': 'Sand on the north coast, fishing boats of Tanjung Bumi',
  'Pantai Kenjeran': 'Kenjeran Beach',
  'Patung Suro dan Boyo di tepi Selat Madura': 'Statue of the shark and the crocodile by the Madura Strait',
};
const asal = new WeakMap(), asalA = new Map(), dengar = new Set(), ATR = ['title', 'aria-label', 'placeholder', 'alt'];
export let bahasa = 'id'; try { if (JSON.parse(localStorage.getItem(KEY))?.bahasa === 'en') bahasa = 'en'; } catch { /* private mode */ } // saved by main.js with the other options
const kata = (s) => (bahasa === 'en' && typeof s === 'string' && Object.hasOwn(KAMUS, s) ? KAMUS[s] : s);
export const t = (x) => typeof x === 'function' ? String(x()) : Array.isArray(x) ? kata(x[0]).replace(/\{(\d)\}/g, (_, i) => t(x[+i + 1])) : String(kata(x ?? ''));
export const koma = (s) => (bahasa === 'en' ? s : s.replace('.', ',')); // decimal sign; cheap enough for every picture
export function simpul(x) { const n = document.createTextNode(t(x)); asal.set(n, x); return n; }
export function tulis(el, x) { const n = el.firstChild, s = t(x); if (n?.nodeType === 3 && !n.nextSibling) { if (n.data !== s) n.data = s; asal.set(n, x); } else el.replaceChildren(simpul(x)); }
export function atribut(el, nama, x) { let o = asalA.get(el); if (!o) asalA.set(el, (o = {})); o[nama] = x; el.setAttribute(nama, t(x)); }
export function saat(f) { dengar.add(f); f(); } // f runs now and after every change of language
export function ganti(k) {
  bahasa = k === 'en' ? 'en' : 'id'; document.documentElement.lang = bahasa; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); for (let n; (n = w.nextNode()); ) if (asal.has(n)) { const s = t(asal.get(n)); if (n.data !== s) n.data = s; }
  for (const [el, o] of asalA) if (el.isConnected) for (const a in o) el.setAttribute(a, t(o[a])); else asalA.delete(el); for (const f of dengar) f();
}
{ // the fixed texts of the page
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); for (let n; (n = w.nextNode()); ) { const k = n.data.trim(); if (!Object.hasOwn(KAMUS, k)) continue; const [a, b] = n.data.split(k); asal.set(n, () => a + kata(k) + b); }
  for (const el of document.body.querySelectorAll('[' + ATR.join('],[') + ']')) for (const a of ATR) if (Object.hasOwn(KAMUS, el.getAttribute(a) || '')) atribut(el, a, el.getAttribute(a));
  if (bahasa === 'en') ganti('en');
}
