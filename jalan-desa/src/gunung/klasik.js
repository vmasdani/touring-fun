// The game's own classical playlist (radio.js, musik.js): free recordings, each CC0 or given to the public domain by its makers (who, licence and source page: CREDITS.md). The files are not in the repository or the app: they lie in a storage bucket.
// KLASIK is the address of their folder, ending in '/'. While it is empty the playlist is hidden and nothing is asked for. Plain <audio> plays the files, so the bucket needs no CORS rule.
export const KLASIK = 'https://musik.vmasdani.my.id/';
// file name without .mp3, composer, piece, performer, licence (PD: public domain), length in seconds, factor on the volume (from the measured loudness, -19 to -35 dB, so that a quiet piano is heard over the engine). The order is the order of play: piano, quartet and orchestra in turn
export const LAGU = [
  ['grieg_morning', 'Edvard Grieg', 'Peer Gynt: Morning Mood', 'Czech National Symphony Orchestra', 'PD', 229, 0.84],
  ['bach_wtc1_prelude1', 'Johann Sebastian Bach', 'Prelude in C, BWV 846', 'Kimiko Ishizaka', 'CC0', 162, 1.7],
  ['dvorak_american_4', 'Antonín Dvořák', 'String Quartet No. 12 "American": Finale', 'Musopen String Quartet', 'PD', 351, 0.91],
  ['chopin_nocturne_9_2', 'Frédéric Chopin', 'Nocturne in E flat, Op. 9 No. 2', 'Musopen', 'CC0', 276, 0.88],
  ['mozart_figaro', 'Wolfgang Amadeus Mozart', 'The Marriage of Figaro: Overture', 'Czech National Symphony Orchestra', 'PD', 241, 0.6],
  ['haydn_lark_1', 'Joseph Haydn', 'String Quartet "The Lark": Allegro moderato', 'Musopen String Quartet', 'PD', 371, 1.1],
  ['chopin_waltz_64_2', 'Frédéric Chopin', 'Waltz in C sharp minor, Op. 64 No. 2', 'Musopen', 'CC0', 230, 0.79],
  ['brahms_sym3_3', 'Johannes Brahms', 'Symphony No. 3: Poco allegretto', 'Czech National Symphony Orchestra', 'PD', 370, 1.7],
  ['schubert_d664_2', 'Franz Schubert', 'Sonata in A, D. 664: Andante', 'Paul Pitman', 'PD', 290, 0.81],
  ['dvorak_american_2', 'Antonín Dvořák', 'String Quartet No. 12 "American": Lento', 'Musopen String Quartet', 'PD', 471, 1.3],
  ['bach_goldberg_aria', 'Johann Sebastian Bach', 'Goldberg Variations: Aria', 'Kimiko Ishizaka', 'CC0', 299, 1.7],
  ['grieg_anitra', 'Edvard Grieg', 'Peer Gynt: Anitra\'s Dance', 'Czech National Symphony Orchestra', 'PD', 239, 1.7],
  ['chopin_prelude_28_15', 'Frédéric Chopin', 'Prelude in D flat, Op. 28 No. 15 "Raindrop"', 'Musopen', 'CC0', 295, 0.72],
  ['mendelssohn_italian_2', 'Felix Mendelssohn', 'Symphony No. 4 "Italian": Andante con moto', 'Czech National Symphony Orchestra', 'PD', 347, 1.1],
  ['haydn_lark_2', 'Joseph Haydn', 'String Quartet "The Lark": Adagio cantabile', 'Musopen String Quartet', 'PD', 291, 1.4],
  ['chopin_waltz_69_1', 'Frédéric Chopin', 'Waltz in A flat, Op. 69 No. 1', 'Musopen', 'CC0', 248, 1],
  ['schubert_d664_3', 'Franz Schubert', 'Sonata in A, D. 664: Allegro', 'Paul Pitman', 'PD', 347, 0.6],
  ['mozart_sym40_1', 'Wolfgang Amadeus Mozart', 'Symphony No. 40: Molto allegro', 'Czech National Symphony Orchestra', 'PD', 358, 0.62],
  ['bach_wtc1_prelude9', 'Johann Sebastian Bach', 'Prelude in E, BWV 854', 'Kimiko Ishizaka', 'CC0', 104, 1.4],
  ['suk_meditation', 'Josef Suk', 'Meditation', 'Musopen String Quartet', 'PD', 405, 0.7],
  ['haydn_lark_3', 'Joseph Haydn', 'String Quartet "The Lark": Menuetto', 'Musopen String Quartet', 'PD', 226, 1.4],
  ['chopin_nocturne_27_2', 'Frédéric Chopin', 'Nocturne in D flat, Op. 27 No. 2', 'Musopen', 'CC0', 377, 0.68],
].map(([f, k, n, p, l, d, v]) => ({ f: f + '.mp3', k, n, p, l, d, v }));
