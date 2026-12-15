# УВМ — вариант 25

Практическая работа №3. CSV-ассемблер: каждая строка имеет формат
`мнемоника,B,C`, числа десятичные. Пустые строки пропускаются.

| Команда | Семантика |
|---|---|
| load,B,C | R[C] = B |
| read,B,C | R[B] = M[R[C]] |
| write,B,C | M[R[B]] = R[C] |
| rol,B,C | R[C] = ROL(R[C], M[B]) |

Этап 1: `python3 -m src.assembler examples/spec.csv spec.bin --test`.
