#Spesifikasi Untuk CutFlow Plugin
    - CutFlow Plugin dibuat untuk memangkas durasi pengeditan / color grading foto / video saat menggunakan DaVinci Resolve 21 Studio
    - Dengan Flow yang biasanya dipakai ketika sudah membuat photo Album atau timeline, akan dipangkas atau dipermudah flow nya dari > membuat CST in > add node NR add > node WB > add node Exposure > add node Contrast > add node Saturation > Add hallation Node > Add Glow effect Node > Add node HSL > Add Tone Node > Add CST out node > Lalu penerapan LUT pada Node terakhir.
    - CutFLow akan melakukan efisiensi Flow diatas hanya dalam satu plugin.
    - Plugin dapat berupa Slider parameter dan dapat diinput secara manual, gunakan standard yang biasa di gunakan Davinci untuk parameter diatas.
    - CutFlow nantinya juga akan memiliki beberapa Node Master template bawaan.
    - CutFLow juga nantinya akan menyediakan LUT bawaan, sudah ku siapkan di D:\Mini Project\CutFlow\LUT CutFlow.
    - Jadi intinya pembuatan CutFLow ini akan mencakup kebutuhan user dalam : Pembuatan Power Grade, Color Grading, dan Post Production.

#Spesifikasi untuk CutFlow Copy Preset : 
    - Pada CutFlow nantinya juga akan ada fitur untuk Copy Preset, Preset dapat di input menggunakan Format foto Jpg / Jpeg / png.
    - Ketika referensi akan di ioleh User, maka plugin akan memproses warna yang ada pada foto referensi tersebut lalu di Transformasi menjadi nilai parameter yang akan digunakan pada nodes CST in, NR, WB, Exposure, Contrast, Saturation, Hallation, Glow, HSL, Tone, dan CST out.nput  Menjadi satuan NodeGrade yang sudah di pisah sesuai dengan tiap parameter yang sudah di dapat.
    - Dan nantinya pada plugin nilai parameter nya akan menyesuikan preset tersebut.
    - Jadi nanti terdapat 2 pilihan untuk user merubah parameter nya 1. Melalui Node Grade atau 2. Melalui Plugin