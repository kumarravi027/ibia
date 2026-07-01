open(i,"download_stats.txt");
%$cnt_freq = {};
while($a=<i>){
	chomp($a);
	@all = split(/\t/,$a);
	$id = $all[0];
	$cnt = $all[1];
	$cnt_freq{"$id"} = $cnt_freq{"$id"}+$cnt; 
}
foreach $k(keys %cnt_freq){
	print"$k\t$cnt_freq{$k}\n";
}
