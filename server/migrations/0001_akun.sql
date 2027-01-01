-- Player accounts and the cloud save (akun.js). Times are ms since 1970, UTC.
-- akun: lipat is the folded name (lipatNama in stats.js), which makes it unique; sandi and kode are hashes as iterations$salt$hash, each with a salt of its own; tanda and tandaN: the quiet flag and how often it was set
CREATE TABLE akun (id INTEGER PRIMARY KEY, nama TEXT NOT NULL, lipat TEXT NOT NULL UNIQUE, sandi TEXT NOT NULL, kode TEXT NOT NULL, dibuat INTEGER NOT NULL, dilihat INTEGER NOT NULL, tanda INTEGER NOT NULL DEFAULT 0, tandaN INTEGER NOT NULL DEFAULT 0);
-- sesi: one row per login; token is the SHA-256 of the session token
CREATE TABLE sesi (token TEXT PRIMARY KEY, akun INTEGER NOT NULL REFERENCES akun (id) ON DELETE CASCADE, dibuat INTEGER NOT NULL, dipakai INTEGER NOT NULL, habis INTEGER NOT NULL) WITHOUT ROWID;
CREATE INDEX sesi_akun ON sesi (akun);
-- simpan: the newest save of an account; harta: net worth in rupiah, km: kilometres ridden
CREATE TABLE simpan (akun INTEGER PRIMARY KEY REFERENCES akun (id) ON DELETE CASCADE, rev INTEGER NOT NULL, data TEXT NOT NULL, t INTEGER NOT NULL, harta INTEGER NOT NULL, km REAL NOT NULL);
-- perangkat: the visitor ids of the devices that logged in
CREATE TABLE perangkat (akun INTEGER NOT NULL REFERENCES akun (id) ON DELETE CASCADE, vid TEXT NOT NULL, PRIMARY KEY (akun, vid)) WITHOUT ROWID;
-- jatah: new accounts per day (UTC). Counted here and not in akun, so that deleting accounts does not make room for new ones
CREATE TABLE jatah (hari TEXT PRIMARY KEY, baru INTEGER NOT NULL) WITHOUT ROWID;
