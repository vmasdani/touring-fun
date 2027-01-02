-- Inviting friends (akun.js, AJAK). Apply it before the deploy of the server that needs it: without the table the save routes answer 404.
-- ajakan: one row per newcomer who opened an invitation. vid is the visitor id of the newcomer and is unique, so a newcomer counts once ever; the row stays when the inviter's account is deleted. t: when the link was opened; hari: the day (WIB, days since 1970) from which the reward may be collected, NULL until the newcomer has finished a job; diambil: when a save that holds the reward was stored, 0 before
CREATE TABLE ajakan (id INTEGER PRIMARY KEY AUTOINCREMENT, vid TEXT NOT NULL UNIQUE, pengajak INTEGER REFERENCES akun (id) ON DELETE SET NULL, t INTEGER NOT NULL, hari INTEGER, diambil INTEGER NOT NULL DEFAULT 0);
CREATE INDEX ajakan_pengajak ON ajakan (pengajak, hari);
-- is this device one of an account? (perangkat is keyed by account first)
CREATE INDEX perangkat_vid ON perangkat (vid);
-- jatah: newcomers written down per day (UTC)
ALTER TABLE jatah ADD COLUMN ajak INTEGER NOT NULL DEFAULT 0;
