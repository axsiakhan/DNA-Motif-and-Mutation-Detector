#Trie is implemented as a nested dictionary

# - '$' marks the end of a complete sequence
#
# Example after inserting "ATG" and "ATC":
# {
#   'A': {
#     'T': {
#       'G': {'$': True},
#       'C': {'$': True}
#     }
#   }
# }

# endofsequence marker for e.g. ATG
end='$'

def create_trie():
    #creates and returns a new, empty Trie
    #Time Complexity: O(1)
    
    return {}

def insert(trie,sequence): 
    # Adds a DNA sequence into the Trie
    #Time Complexity: O(n)

    sequence=sequence.upper() 
    current=trie # start at the root; acts like a pointer; prevents overwriting
    for char in sequence:
        if char not in current:
            current[char]={}   
        current=current[char]  
    current[end]=True          

def search(trie,sequence): 
    # Returns True if the exact sequence exists in the Trie
    #Time Complexity: O(n)
    sequence=sequence.upper()
    current=trie
    for char in sequence:
        if char not in current:
            return False         
        current=current[char]
    if end in current: #example: for cases where user searches for AT but ATG exists and not AT
        return True
    else:
        return False
    
def delete(trie,sequence):
    #Time Complexity: O(n)
    sequence=sequence.upper()
    #if not search(trie, sequence):
        #print(f"'{sequence}' not found.")
        #return
    path=[]
    current=trie
    for char in sequence:
        path.append((current, char))
        current=current[char]
    del current[end]
    for parent,char in reversed(path):
        if len(parent[char])==0:
            del parent[char]
        else:
            break

def prefix_search(trie, prefix): 
    # Returns all sequences in the Trie that start with the given prefix
    #Time Complexity: O(n+t)
    prefix=prefix.upper()
    current=trie
    for char in prefix:  #navigating to the end of the prefix
        if char not in current:
            return []            
        current=current[char]
    results = [] #collecting all sequences that branch from this point
    collect_sequences(current,prefix,results)
    return results

def collect_sequences(node,current_sequence,results): 
    #collects all complete sequences from a given node
    #Time Complexity: O(t)

    if end in node:
        results.append(current_sequence)
    for char,child_node in node.items():
        if char!=end: #To skip the end marker
            collect_sequences(child_node,current_sequence + char, results)



# MUTATION DETECTION
# Returns all sequences that differ from the given sequence
# by exactly 1 character (one point mutation)

def find_mutations(trie, sequence): 
    # Returns all sequences that differ from the given sequence; by exactly 1 character
    #Time Complexity: O(n^2)
    sequence=sequence.upper()
    dna_bases=["A", "T","G","C"]
    mutation_results=[]

    for i in range(len(sequence)):
        orignal_char=sequence[i]
        for base in dna_bases:
            if base== orignal_char: #To skip the original base
                continue
            mutated=sequence[:i]+base+sequence[i+1:]

            if search(trie,mutated):
                mutation_results.append(mutated)
    return mutation_results



#BRUTE FORCE FUNCTIONS
def brute_force_search(sequence_list, sequence):
    #searches for an exact match by scanning every sequence in the list
    sequence=sequence.upper()
    for stored_sequence in sequence_list:
        if stored_sequence==sequence:
            return True
    return False


def brute_force_prefix_search(sequence_list,prefix):
    #finds all sequences thats tart with the given prefix by checking every elment
    prefix=prefix.upper()
    results=[]

    for stored_sequence in sequence_list:
        if stored_sequence.startswith(prefix):
            results.append(stored_sequence)
    return results

def brute_force_find_mutations(sequence_list, sequence):
    #finds all sequences that differ from the given sequence by exactly one character, by comparing every sequence in the list character by character
    sequence=sequence.upper()
    results=[]

    for stored_sequence in sequence_list:
        if len(stored_sequence)!=len(sequence):
            continue #sequences of different leghts can't be 1 mutation apart
        diffrences=0
        for i in range(len(sequence)):
            if stored_sequence[i]!= sequence[i]:
                diffrences+=1
        if diffrences==1:
            results.append(stored_sequence)
    return results

    