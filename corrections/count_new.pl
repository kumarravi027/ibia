#!/usr/bin/perl
use strict;
use warnings;
use File::Find;

my $file = "zip_file_nms.txt";
my $total = 0;

open(my $fh, "<", $file) or die "Cannot open $file: $!";

while (my $dir = <$fh>) {
    chomp($dir);
    next unless -d $dir;

    find(
        sub {
            $total++ if -f $_;
        },
        $dir
    );
}

close($fh);

print "Total files: $total\n";
