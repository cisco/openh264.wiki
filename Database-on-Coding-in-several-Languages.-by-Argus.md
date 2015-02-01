# 1.Arrays and pointers
***

# 1.2 Arraygrensoverschrijding

***
### vb1.
   `int a[1000];`
   'for (i=0;i<1000;i++) a[i] = 2 * i;'
### vb2.
   #include <stdlib.h>
   #include <string.h>
...
   'p = (char*)malloc(strlen(str) + 1));'
   'strcpy(p, str);'
# 1.3 Geavanceerd Pointergebruik.
***
   'void verwissel(int *p, int *q)'
   '{   int h = *p;
        *p = *q;
        *q = h;
     }'