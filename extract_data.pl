open(i,"ibia_order.txt");
while($a=<i>){
	chomp($a);
system"grep -w '$a' updated_data_929.csv";
}
