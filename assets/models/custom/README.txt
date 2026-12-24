Drop your own motorbike models here (glTF binary, .glb):

  bebek.glb   replaces the Bebek (cub)
  matic.glb   replaces the Matic (scooter)
  sport.glb   replaces the Sport

The game scales the model to real length, puts it on the ground and turns its longest side forward.
If it faces backwards, add a file with the same name and .json, for example bebek.json:

  { "rot": 3.14159, "len": 1.9 }

"rot" is an extra turn in radians, "len" the length in metres.
Check the model's license and add it to CREDITS.md.
