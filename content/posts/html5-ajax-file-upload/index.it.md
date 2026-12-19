---
title: Upload di file in Ajax con HTML5
description: Carica file senza ricaricare la pagina con un form HTML5, FormData e XMLHttpRequest; i browser vecchi possono ripiegare sull'upload standard.
date: '2015-09-25'
url: /it/html5-ajax-file-upload/
slug: html5-ajax-file-upload
topic: programming
topics:
- programming
tags:
- html5
- ajax
- jquery
- php
---
Mi capita spesso di dover scrivere form HTML per caricare dei file e, visto che voglio qualcosa di reattivo senza ricaricare l'intera pagina, ho deciso di scrivere un piccolo script come esempio per la prossima volta che mi servirà qualcosa di simile. L'esempio seguente dovrebbe essere compatibile con tutti i browser, ma la parte davvero *dinamica* è disponibile solo nei browser recenti che supportano l'oggetto **FormData** di *XMLHttpRequest2*. I browser vecchi dovrebbero poter caricare i file nel modo tradizionale (standard) con poche modifiche lato server.

L'esempio seguente crea un form per caricare file PDF (il controllo è alla riga 34) e mostra l'elenco dei file caricati dentro l'elemento `<div>` con classe *result*.

`index.html`

```html
<!DOCTYPE html>
<html lang="en">
    <head>
        <meta charset="utf-8">
        <title>Ajax upload example</title>
        <link type="text/css" rel="stylesheet" href="https://maxcdn.bootstrapcdn.com/bootstrap/3.3.5/css/bootstrap.min.css" />
        <link rel="stylesheet" href="https://maxcdn.bootstrapcdn.com/font-awesome/4.4.0/css/font-awesome.min.css" />
        <script type="text/javascript" src="https://code.jquery.com/jquery-2.1.4.min.js"></script>
        <script type="text/javascript">
            function TransferCompleteCallback(content){
                // we might want to use the transferred content directly
                // for example to render an uploaded image
            }

            $( document ).ready(function() {
                var input = document.getElementById("input_files");
                var formdata = false;

                if (window.FormData) {
                    formdata = new FormData();
                    $("#btn_submit").hide();
                    $("#loading_spinner").hide();
                }

                $('#input_files').on('change',function(event){
                    var i = 0, len = this.files.length, img, reader, file;
                    //console.log('Number of files to upload: '+len);
                    $('#result').html('');
                    $('#input_files').prop('disabled',true);
                    $("#loading_spinner").show();
                    for ( ; i < len; i++ ) {
                        file = this.files[i];
                        //console.log(file);
                        if(!!file.name.match(/.*\.pdf$/)){
                                if ( window.FileReader ) {
                                    reader = new FileReader();
                                    reader.onloadend = function (e) { 
                                        TransferCompleteCallback(e.target.result);
                                    };
                                    reader.readAsDataURL(file);
                                }
                                if (formdata) {
                                    formdata.append("files[]", file);
                                }
                        } else {
                            $("#loading_spinner").hide();
                            $('#input_files').val('').prop('disabled',false);
                            alert(file.name+' is not a PDF');
                        }
                    }
                    if (formdata) {
                        $.ajax({
                            url: "/process_files.php",
                            type: "POST",
                            data: formdata,
                            processData: false,
                            contentType: false, // this is important!!!
                            success: function (res) {
                                var result = JSON.parse(res);
                                $("#loading_spinner").hide();
                                $('#input_files').val('').prop('disabled',false);
                                if(result.res === true){
                                    var buf = '<ul class="list-group">';
                                    for(var x=0; x<result.data.length; x++){
                                        buf+='<li class="list-group-item">'+result.data[x]+'</li>';
                                    }
                                    buf += '</ul>';
                                    $('#result').html('<strong>Files uploaded:</strong>'+buf);
                                } else {
                                    $('#result').html(result.data);
                                }
                                // reset formdata
                                formdata = false;
                                formdata = new FormData();
                            }
                        });
                    }
                    return false;
                });
            });
        </script>
    </head>
    <body>
        <div id="container" style="margin-top:50px;">
            <div class="col-sm-offset-2 col-sm-8">
                <div class="panel panel-default">
                    <div class="panel-heading">
                        <h3 class="panel-title">Ajax upload example</h3>
                    </div>
                    <div class="panel-body">
                        <form method="post" enctype="multipart/form-data"  action="/process_files.php">
                            <input type="file" name="files[]" id="input_files" multiple />
                            <button type="submit" id="btn_submit" class="form-control">Upload Files!</button>
                        </form>
                        <br />
                        <div id="loading_spinner"><i class="fa fa-spinner fa-pulse"></i> Uploading</div>
                        <div id="result"></div>
                    </div>
                </div>
            </div>
        </div>
    </body>
</html>
```

`process_files.php`

```php
<?php
// here we should add all validity checks on $_GET and $_POST
// before processing the files
$res = array(); 
foreach ($_FILES["files"]["error"] as $key => $error)
{
    if ($error == UPLOAD_ERR_OK)
    {
        $name = $_FILES["files"]["name"][$key];
        if(file_exists('uploads/'.$name))
        {
            unlink('uploads/'.$name);
        }
        move_uploaded_file( $_FILES["files"]["tmp_name"][$key], "uploads/" . $name);
        $res[] = $name;
    }
    else
    {
        echo json_encode(array('res'=>FALSE,'data'=>'Error uploading '.$name));
        exit(1);
    }
}
echo json_encode(array('res'=>TRUE,'data'=>$res));
exit(0);
```

I componenti principali dello script sono i seguenti:

 - L'oggetto *FormData* di XMLHttpRequest2.
 - L'attributo *multiple* del campo HTML di input file.
 - L'oggetto *FileReader* della nuova File API.

Ricorda di applicare tutti i controlli necessari nello script PHP lato server.

Nota la funzione ```TransferCompleteCallback()``` alla riga 10, che si può usare per ottenere il contenuto dei file una volta trasferiti. Può essere utile, per esempio, per mostrare direttamente a schermo le immagini caricate senza fare una richiesta aggiuntiva al server per riaverle indietro.
