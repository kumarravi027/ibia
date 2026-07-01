open(my $fh, "<", "zip_file_nms.txt") or die $!;

$cnt = 0;
while (my $a = <$fh>) {
    chomp($a);

    my $count = `ls '$a'/*.dcm 2>/dev/null | wc -l`;
    chomp($count);

    print "$a\t$count\n";
    $cnt = $cnt + $count;
}

close($fh);
print"Total Images: $cnt\n";
