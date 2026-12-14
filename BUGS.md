\# Bug Fix Documentation



\## 1. hex\_to\_rgb()

\*\*Bug:\*\* The function did not handle the `#` prefix in hexadecimal colour codes.



\*\*Fix:\*\* Removed the `#` prefix before converting the hexadecimal value into RGB.



\## 2. format\_inr()

\*\*Bug:\*\* The function used international digit grouping instead of Indian digit grouping.



\*\*Fix:\*\* Implemented Indian numbering format with the correct comma placement.



\## 3. pct\_share()

\*\*Bug:\*\* The function used the maximum value instead of the sum of all values to calculate percentages.



\*\*Fix:\*\* Changed the denominator to the total sum of the values.



\## 4. moving\_average()

\*\*Bug:\*\* The function used an incorrect slice that excluded the current value.



\*\*Fix:\*\* Corrected the slice to include the current value and the required previous values.



\## 5. scale\_colour()

\*\*Bug:\*\* The function used an incorrect normalization formula.



\*\*Fix:\*\* Changed the formula to normalize using the difference between the maximum and minimum values.



\## 6. nice\_ceiling()

\*\*Bug:\*\* The function did not preserve values that were already nice axis limits.



\*\*Fix:\*\* Changed the comparison condition to include values equal to the current step.



\## Testing



All seven automated tests passed successfully using pytest.



Command: `python -m pytest -v`



Result: \*\*7 passed\*\*

