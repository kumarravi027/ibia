open(i,"withdrawn_patients_ids_final.txt");
while($a=<i>){
chomp($a);
print"$a\n";
system"rm -rf $a/";
system"rm -rf $a.zip";
system"rm -rf HNC_data/$a.zip";

}
