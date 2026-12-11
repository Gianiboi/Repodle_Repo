/* 
Recursive Javascript program to count total number of consonants
 This code is contributed by jana_sayantan -> https://www.geeksforgeeks.org/dsa/count-consonants-string-iterative-recursive-methods/
*/

// Function to check for consonant
function isConsonant(ch)
{
    // To handle lower case
    ch = ch.toUpperCase();
    
    return (!(ch == 'A' || ch == 'E' ||
              ch == 'I' || ch == 'O' ||
              ch == 'U') && ch.charCodeAt(0) >= 65 && 
                            ch.charCodeAt(0) <= 90) ;
}

// To count total number of consonants from 
// 0 to n-1
function countConsonants(str, n)
{
    if (n == 1)
        return isConsonant(str[0]);

    return countConsonants(str, n - 1) + 
                isConsonant(str[n - 1]);
}

// Example: console.log(countConsonants("Hello", 5));
// Example output:
// 3
