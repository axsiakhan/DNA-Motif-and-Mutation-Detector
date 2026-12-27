
from trie import create_trie, insert, search, prefix_search, find_mutations, delete, brute_force_search, brute_force_prefix_search, brute_force_find_mutations

trie=create_trie()

# Insert some DNA sequences
insert(trie, "ATGC")
insert(trie, "ATCC")
insert(trie, "ATGG")
insert(trie, "GGTA")
insert(trie, "GGTC")
insert(trie, "TTAC")
insert(trie, "TTGC")
insert(trie, "ATAC")

#Same sequence in a plain list, for brute force comparison tests
brute_force_list=["ATGC", "ATCC", "ATGG", "GGTA","GGTC","TTAC",'TTGC',"ATAC"]

print("========== Exact Search Tests ==========")
#should find sequence that were never inserted
print(search(trie, "ATGC"))   # Expected: True
print(search(trie, "ATCC"))   # Expected: True
print(search(trie, "GGTA"))   # Expected: True
print(search(trie, "AAAA"))   # Expected: False (never inserted)
print(search(trie, "AT"))     # Expected: False (AT is a prefix, not a full sequence)
print(search(trie, "atgc"))   # Expected: True (lowercase should still work(lowercase input is normalized to uppercase))

print("\n========== Prefix Search Tests ==========")
#should return all sequences that start with the given prefix
print(prefix_search(trie, "AT"))    # Expected: ATGC, ATCC, ATGG, ATAC(any order)
print(prefix_search(trie, "GG"))    # Expected: GGTA, GGTC (any order)
print(prefix_search(trie, "ATG"))   # Expected: ATGC, ATGG (any order)
print(prefix_search(trie, "CC"))    # Expected: [] (no sequences start with CC)

print("\n========== Mutation Detection ==========")
#find_mutations returns all sequences deffering by 1 character
print(find_mutations(trie, "ATGC"),  "expected: TTGC, ATAC, ATCC, ATGG (any order)")
print(find_mutations(trie, "GGTA"),  "expected: GGTC")
print(find_mutations(trie, "AAAA"),  "expected: []")


print("\n========== Delete Tests ==========")
#delete ATGC aand confirm it's gone, while other sequences are unaffected
delete(trie, "ATGC")
print(search(trie, "ATGC"))   # Expected: False (just deleted)
print(search(trie, "ATGG"))   # Expected: True  (shares prefix, must be unaffected)
print(prefix_search(trie, "AT"))  # Expected: ATCC, ATGG , ATAC (ATGC should be gone)

delete(trie, "AAAA")          # Deleting something that was never inserted
print(search(trie, "ATCC"))   # Expected: True (unaffected by the failed delte)

print("\n========== Brute Force(should match Trie results) ==========")
#brute force runs on the plain list-results must match trie results
print(brute_force_search(brute_force_list, "ATGC"),          "expected: True")
print(brute_force_search(brute_force_list, "AAAA"),          "expected: False")
print(brute_force_prefix_search(brute_force_list, "AT"),     "expected: ATGC, ATCC, ATGG, ATAC")
print(brute_force_prefix_search(brute_force_list, "GG"),     "expected: GGTA, GGTC")
print(brute_force_find_mutations(brute_force_list, "ATGC"),  "expected: ATCC, TTGC, ATAC")
print(brute_force_find_mutations(brute_force_list, "AAAA"),  "expected: []")
 
print("\nAll tests complete.")

