from ete3 import NCBITaxa

ncbi = NCBITaxa()  # First time may download database automatically

taxid = 9606  # Human
lineage = ncbi.get_lineage(taxid)
names = ncbi.get_taxid_translator(lineage)
ranks = ncbi.get_rank(lineage)

# Find phylum
phylum = [names[t] for t in lineage if ranks[t] == 'phylum']

print("Phylum:", phylum[0] if phylum else "Not found")
