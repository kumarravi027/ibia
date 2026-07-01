open(i,"IBIA_exp_id_fnm_with_path_119.txt");
while($a=<i>){
chomp($a);
@all = split(/\t/,$a);
$exp_id = @all[0];
$fnm = @all[1];
$fnm =~ s/\)/\\)/cg;
$fnm =~ s/\(/\\(/cg;
#print"$exp_id\t$fnm\n";
print"$exp_id\t";
system"md5sum /IBIA/IBDCI_100026/IBIA/IBIAP_1000000008/PPS_1000000012/$fnm";
}
