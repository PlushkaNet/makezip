<h1>📚 makezip - powerful yet simple tool for archiving projects</h1>
<p>Only-file program in python for archiving project structurally</p>

## 🚀 Installation

Just copy makezip.py file and ensure that you have python3 installed to run this application

> If you use Windows, you can download makezip.exe build from the releases page

## ✨ Usage
> TL; DR: you can just look into examples directory to get complete view on how to use this tool
### Introducion
makezip uses <code>paths.config</code> files to define how it should behave. <code>paths.config</code> files are easy-to-write and easy-to-read configiration files with list of files should be archived and exceptions
<p><b>Take a closer look to this one <code>paths.config</code> file</b></p>
<pre>
-hierarchy
my_project_directory
-remove
cache_file
</pre>
In this case, we define some kind of directory called <code>my_project_directory</code> and also we define exception - <code>cache_file</code>
<p><b>This means that directory with all files inside will be archived, except files with name <code>cache_file</code>. This files will be skipped</b></p>
<p>Let's imagine following directory structure:</p>
<pre>
my_project_directory/
    | - main.py
    | - README.md
    | - cat_photo.jpg
    | - cache_file
    | - cache_dir/
        | -- cache_file
</pre>
<b>In this case, output .zip archive will have the following structure:</b>
<pre>
my_project_directory/
    | - main.py
    | - README.md
    | - cat_photo.jpg    # file cache_file was deleted!
    | - cache_dir/       # file inside also was deleted!
</pre>
As you can see, all names separated by newline after <code>-remove</code> flag will be <b>removed</b>. And all entries separated by newlines after <code>-hierarchy</code> flag will also be archived

### Renaming files and directories
In makezip <code>paths.config</code> file, you can easily choose name for some kinds of source files to be saved with in completed .zip archive
<p><b>Take a look at this one example</b></p>
<pre>
-hierarchy
my_project_directory project
-remove
cache_file
</pre>
In this case, output .zip archive structure will be:
<pre>
project/
    | - main.py
    | - README.md
    | - cat_photo.jpg
    | - cache_dir/
</pre>
As you can see, <code>my_project_directory</code> was renamed to simply <code>project</code>, and also files with name <code>cache_file</code> were deleted successfully
<p>So you can just rename files and directories in this way</p>

### Renaming files and directories inside directories
Also, you can rename files inside directories with the following syntax in your <code>paths.config</code> file:
<pre>
-hierarchy
my_project_directory
my_project_directory/main.py my_project_directory/program.py
my_project_directory/cache_dir/cache_file my_project_directory/cache_dir/not_a_cache_file
-remove
cache_file
</pre>
<b>❗ Be sure that you included common my_project_directory, or only <code>my_project_directory/program.py</code> will be saved!</b>
<p>In this case, your archive structure will be following:</p>
<pre>
my_project_directory/
    | - program.py
    | - README.md
    | - cat_photo.jpg
    | - cache_dir/
        | - not_a_cache_file # not deleted, because we renamed it
</pre>

### Copying files and directories

## Syntax of paths.config file
TODO: complete