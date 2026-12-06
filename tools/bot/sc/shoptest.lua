-- Test level for tools/bot/sc/ag_shop.py (#wizloaddes shoptest):
-- four shops along a hall.
des.level_init({ style="solidfill", fg=" " })
des.level_flags("mazelevel", "noflip")
des.map({ halign = "center", valign = "center", map = [[
-------------------------
|.....|.....|.....|.....|
|.....|.....|.....|.....|
|.....|.....|.....|.....|
|--+-----+-----+-----+--|
|.......................|
-------------------------
]] })
des.region({ region={00,00,24,06}, lit=1, type="ordinary", irregular=false })
des.region({ region={01,01,05,03}, lit=1, type="weapon shop", filled=1 })
des.region({ region={07,01,11,03}, lit=1, type="shop", filled=1 })
des.region({ region={13,01,17,03}, lit=1, type="armor shop", filled=1 })
des.region({ region={19,01,23,03}, lit=1, type="scroll shop", filled=1 })
des.door("closed", 03, 04)
des.door("closed", 09, 04)
des.door("closed", 15, 04)
des.door("closed", 21, 04)
