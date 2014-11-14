This page is about the example of encoder usage

.. contents:: 
    :local: 
    :depth: 2


	
Brief
======	


How to update
==============

2.How to update
===============

Step 1: use
-----------


::

  ddd
 
Step 2: use

::

  ddd
 
Step 3: use

::

  ddd
 
Step 4: use

::

  ddd
 
Step 5: use

::

  ddd
 


	
Doxygen documentation format
============================

   - ///> : for single line comment.
   - /** my comments */ : for multi-line comments.
   - @page: new page in html page, current tool.
      can add more than one page under single wiki page.	  
   - @brief: brief inroduction for class,structure , function or pages etc.
   - @param: function parameters description.
   - @return: return value description.
   - @code ... @endcode: for example code.
 
  For more doxgen documentation format, please refer to []()
  
  For doxygen configration,please refer to []()
 
	
How to change the page layout
=============================


Tool Requirement
========================
  In order to transform API comments into wiki page,tow tools are needed,doxygen and phython.
doxygen
-------
  doxygen is used to generate intermediate xml files which used in python script in next step.
  Please go to doxugen official website [doxygen](http://www.stack.nl/~dimitri/doxygen/) , and choose correct package
  based on you OS.
python
-------
  Python script of this tool is used to transform the intermediate xml files into wiki format page.Please go to python official website [Python](https://www.python.org/) and choose correct package bases on your OS.The default version of this tools is python 2.7.

  In addition, lxml library is needed to parse xml files.You can run below command line to install lxml library.

    - For Mac OS or Windows： easy_install lxml

 And you can refer to [lxml installation](http://lxml.de/installation.html)
 
 
  


