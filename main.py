# Interactive menu for the DNA Mutation Detection System
# Lets the user insert sequences and run operations on the Trie

import time
from trie import create_trie,insert,search,prefix_search,find_mutations,delete,brute_force_find_mutations,brute_force_prefix_search,brute_force_search


def is_valid_dna(sequence): 
    #To enure only valid DNA characters are entered
    #Time Complexity: O(n); loops through the sequence only once
    sequence=sequence.upper()
    flag=True
    for char in sequence:
        if char not in "ATCG":
            flag=False
    return flag


def main():

    print("DNA Mutation Detection System")

    trie=create_trie()  
    brute_force_list=[]

    while True:
        print("---MENU---")
        print("1. Insert a DNA sequence")
        print("2. Search for an exact sequence")
        print("3. Prefix search (find all sequences with a given prefix)")
        print("4. Mutation detection (find sequences with 1 mutation)")
        print("5. Delete a DNA sequence")
        print("6. Compare Trie with Brute Force performance")
        print("7. Exit")

        choice=int(input("Enter your choice (1-7): "))

        if choice==1:
            
            seq=input("Enter DNA sequence to insert (A, T, C, G only): ").strip()
            if is_valid_dna(seq):
                insert(trie,seq)
                brute_force_list.append(seq.upper())
                print(f"'{seq.upper()}' inserted successfully.")
            else:
                print("Invalid sequence! Only A, T, C, G are allowed.")

        elif choice==2:
                       
            seq=input("Enter DNA sequence to search: ").strip()
            if is_valid_dna(seq):
                result=search(trie, seq)
                if result:
                    print(f"'{seq.upper()}' FOUND.")
                else:
                    print(f"'{seq.upper()}' NOT found.")
            else:
                print("Invalid sequence! Only A, T, C, G are allowed.")

        elif choice==3:
            
            prefix=input("Enter prefix to search (A, T, C, G only): ").strip()
            if is_valid_dna(prefix):
                results=prefix_search(trie, prefix)
                if results:
                    print(f"Sequences starting with '{prefix.upper()}': {results}")
                else:
                    print(f"No sequences found with prefix '{prefix.upper()}'.")
            else:
                print("Invalid prefix! Only A, T, C, G are allowed.")

        elif choice==4:
            
            seq=input("Enter DNA sequence to find mutations of: ").strip()
            if is_valid_dna(seq):
                results=find_mutations(trie, seq)
                if results:
                    print(f"Sequences with 1 mutation from '{seq.upper()}': {results}")
                else:
                    print(f"No sequences with exactly 1 mutation found for '{seq.upper()}'.")
            else:
                print("Invalid sequence! Only A, T, C, G are allowed.")
                
        elif choice==5:
            
            seq=input("Enter DNA sequence to delete: ").strip()
            if is_valid_dna(seq):
                if search(trie,seq):          
                    delete(trie, seq)
                    #Also remove from brute force list to keep both in sync
                    if seq.upper() in brute_force_list:
                        brute_force_list.remove(seq.upper())
                    print(f"'{seq.upper()}' deleted successfully.")
                else:
                    print(f"'{seq.upper()}' not found.")
            else:
                print("Invalid sequence! Only A, T, C, G are allowed.")
        
        elif choice ==6:
            # PERFORMANCE COMPARISON, Trie vs Brute Force
            # This shows how much faster the Trie is compared to a plain list search
            print("\n--- Trie vs Brute Force Performance Comparison ---")
            print(f"(Currently {len(brute_force_list)} sequence(s) are stored)\n")
 
            if len(brute_force_list) == 0:
                print("No sequences inserted yet. Please insert some sequences first (option 1).")
            else:
                op = input("Which operation to compare?\n  a) Exact search\n  b) Prefix search\n  c) Mutation detection\nYour choice: ").strip().lower()
 
                if op == 'a':
                    seq = input("Enter sequence to search for: ").strip()
                    if not is_valid_dna(seq):
                        print("Invalid sequence!")
                    else:
                        seq_upper = seq.upper()
 
                        # --- Trie search ---
                        start = time.perf_counter()
                        trie_result = search(trie, seq_upper)
                        trie_time = time.perf_counter() - start
 
                        # --- Brute force search ---
                        start = time.perf_counter()
                        bf_result = brute_force_search(brute_force_list, seq_upper)
                        bf_time = time.perf_counter() - start
 
                        print(f"\nTrie result:        {trie_result}  |  Time: {trie_time:.8f} seconds")
                        print(f"Brute force result: {bf_result}  |  Time: {bf_time:.8f} seconds")
                        if bf_time > 0 and trie_time > 0:
                            print(f"Trie was {bf_time / trie_time:.1f}x faster (results may vary for small datasets)")
 
                elif op == 'b':
                    prefix = input("Enter prefix: ").strip()
                    if not is_valid_dna(prefix):
                        print("Invalid prefix!")
                    else:
                        prefix_upper = prefix.upper()
 
                        # --- Trie prefix search ---
                        start = time.perf_counter()
                        trie_result = prefix_search(trie, prefix_upper)
                        trie_time = time.perf_counter() - start
 
                        # --- Brute force prefix search ---
                        start = time.perf_counter()
                        bf_result = brute_force_prefix_search(brute_force_list, prefix_upper)
                        bf_time = time.perf_counter() - start
 
                        print(f"\nTrie found {len(trie_result)} match(es)  |  Time: {trie_time:.8f} seconds")
                        print(f"Brute force found {len(bf_result)} match(es)  |  Time: {bf_time:.8f} seconds")
 
                elif op == 'c':
                    seq = input("Enter sequence for mutation detection: ").strip()
                    if not is_valid_dna(seq):
                        print("Invalid sequence!")
                    else:
                        seq_upper = seq.upper()
 
                        # Trie mutation detection
                        start = time.perf_counter()
                        trie_result = find_mutations(trie, seq_upper)
                        trie_time = time.perf_counter() - start
 
                        # --- Brute force mutation detection ---
                        start = time.perf_counter()
                        bf_result = brute_force_find_mutations(brute_force_list, seq_upper)
                        bf_time = time.perf_counter() - start
 
                        print(f"\nTrie found {len(trie_result)} mutation(s)  |  Time: {trie_time:.8f} seconds")
                        print(f"Brute force found {len(bf_result)} mutation(s)  |  Time: {bf_time:.8f} seconds")
 
                else:
                    print("Invalid option.")
 
        # ------------------------------------------------------------------
        elif choice==7:
            # EXIT the program
            print("\nThank you for using the DNA Motif & Mutation Detection System.")
            print("Goodbye! — Team TrieMasters")
            break
 
        # ------------------------------------------------------------------
        else:
            # The user typed something that is not a valid menu option
            print("Invalid choice. Please enter a number between 1 and 7.")
 
 
# This ensures main() is only called when we run this file directly,
# not if another file imports it.
if __name__ == "__main__":
    main()
