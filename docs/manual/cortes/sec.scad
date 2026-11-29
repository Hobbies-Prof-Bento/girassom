include </mnt/project-files/girassom/cad/girassom.scad>
parte = "nada";
qual = "base"; z = 5;
projection(cut = true) translate([0, 0, -z]) { if (qual == "base") base(); else if (qual == "tampa") tampa(); else if (qual == "chassi") chassi(); else if (qual == "tbat") translate([0,0,Z_BAT]) tampa_bateria(); }
