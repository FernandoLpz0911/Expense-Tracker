#include <iostream>

using namespace std;

int main() {
    cout << "Beginning with the finances, tell me the expenses and the frequency" << endl;
    int i = 1;

    while (i != -1) {
        double expense = 0;
        cout << "INPUTTING EXPENSES, insert -1 to move onwards" << endl;

        cout << "Expense " << i << ": ";
        cin >> expense;
        cout << expense << endl;
        
        i++;

    }
    return 0;
}