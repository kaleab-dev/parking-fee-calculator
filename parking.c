#include <stdio.h>
#include <stdlib.h>


void total(int hrs, int mins) {
    if (hrs < 0 || mins < 0 || mins >= 60 || (hrs == 0 && mins == 0)) {     
        fprintf(stderr, "Invalid Input\n");
        exit(1);
    }

    double duration = hrs + (mins / 60.0);  
    double amount = 0.0;

    if (duration > 24.0) {
        fprintf(stderr, "Invalid Input\n");
        exit(1);
    } else if (duration <= 2.0) {
        amount = duration * 3.0;                // 3 Euros per hour for the first 2 hours
    } else if (duration <= 5.0) {
        amount = (2 * 3.0) + (duration - 2.0) * 2.0; // 6 Euros for first 2 hrs, then 2 Euros/hr
    } else {
        amount = 15.0;                          // 15 Euros flat for over 5 hours up to 24 hours
    }

    printf("The total amount is %.2f Euros.\n", amount);
}


int main(int argc, char *argv[]) {     //argc counts the number of inputs, while argv stores them 

    // User must enter atleast 3 inputs in the teminal including the file name to run, hours, and minutes
    if (argc < 3) {
        fprintf(stderr, "Invalid Input\n");
        return 1;
    }

    // 1. Declare the two pointers to catch junk text characters
    char *endptr1, *endptr2;

    // 2. Pass all 3 required arguments to strtol: (the string, the pointer address, base-10 math)
    int hrs = (int)strtol(argv[1], &endptr1, 10);
    int mins = (int)strtol(argv[2], &endptr2, 10);

    // 3. If either pointer didn't reach the clean end of the text, someone typed letters!
    if (*endptr1 != '\0' || *endptr2 != '\0') {
        fprintf(stderr, "Invalid Input\n");
        return 1;
    }

    total(hrs, mins); 
    return 0;
}