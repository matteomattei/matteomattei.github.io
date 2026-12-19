---
title: Subversion, webdav, LDAP e restrizioni sulle cartelle
description: Configura un server Subversion su Linux con Apache WebDAV, autenticazione LDAP e regole di accesso per cartella usando mod_authz_svn.
date: '2012-05-17'
url: /it/subversion-webdav-ldap-and-folder-restrictions/
slug: subversion-webdav-ldap-and-folder-restrictions
topic: linux
topics:
- linux
tags:
- svn
- ldap
- server
- ubuntu
---
Se devi configurare un server svn su Linux con *autenticazione LDAP*, *webdav* e restrizioni specifiche sulle directory, puoi seguire queste istruzioni.

 1. Devi installare subversion e apache sul tuo server Linux (questa parte la salto).
 2. Devi configurare webdav per accedere a svn via http e configurare l'accesso LDAP.

    Assicurati di avere installati e configurati i seguenti moduli di apache:

    ```
    LoadModule authnz_ldap_module modules/mod_authnz_ldap.so
    LoadModule dav_module modules/mod_dav.so
    LoadModule dav_svn_module modules/mod_dav_svn.so
    LoadModule authz_svn_module modules/mod_authz_svn.so
    LoadModule authn_alias_module modules/mod_authn_alias.so
    ```

    Presupposti:

     - Di solito configuro subversion nella cartella **/srv/svn**.
     - Gli utenti autorizzati ad accedere a SVN devono appartenere al gruppo LDAP **CN=SVN-AUTHORIZATION,OU=Groups GSO,DC=test,DC=example,DC=com**

    Modifica */etc/apache2/mods-enabled/dav_svn.conf* (vale per Ubuntu: in altre distribuzioni questo file potrebbe trovarsi altrove) e assicurati di avere le righe seguenti:

    ```
    <Location /svn/>
      # Enable svn over webdav
      DAV svn
      # Set parent path for multiple repositories
      SVNParentPath /srv/svn/
      # Set authentication type
      AuthType Basic
      # Set authentication name
      AuthName "FLR Subversion Repository"
      # Set authorization (permissions) file
      AuthzSVNAccessFile /etc/apache2/dav_svn.authz
      # Allow to list the parent path
      SVNListParentPath On
      # Use LDAP for authentication
      AuthBasicProvider ldap
      # LDAP server is authoritative (so is the final step for autentication)
      AuthzLDAPAuthoritative On
      # LDAP bind user
      AuthLDAPBindDN "CN=svnbind,OU=Users OS,DC=test,DC=example,DC=com"
      # LDAP bind password
      AuthLDAPBindPassword mypassword
      # LDAP URL
      AuthLDAPUrl "ldap://ldap_ip_address:389/DC=test,DC=example,DC=com?sAMAccountName?sub?(&(&(objectClass=user)(objectCategory=person))(memberof=CN=SVN-AUTHORIZATION,OU=Groups GSO,DC=test,DC=example,DC=com))"

      # A valid user is required
      Require valid-user
    </Location>
    ```
 3. Crea il file dei permessi */etc/apache2/dav_svn.authz*
    Avrà il contenuto seguente, in base alle tue esigenze:

    ```
    [groups]
    admin = matteo
    group1 = user1, user2, user3
    group2 = user2
    group3 = user4

    ###################################
    [/]
    * = r
    @admin = rw
    ###################################
    [repository1:/]
    * = rw
    ###################################
    [repository2:/]
    * =
    @admin = rw
    @group1 = rw
    ###################################
    [repository3:/]
    * =
    @admin = rw
    @group2 = rw
    @group1 = r
    ###################################
    [repository4:/]
    * = r
    @admin = rw
    [repository4:/trunk/sources]
    * = r
    @admin = rw
    @group3 = rw
    ###################################</pre>
    ```

    Ora riavvia apache con

    ```
    /etc/init.d/apache2 restart
    ```
 4. Crea i repository.
    Da root esegui i comandi seguenti:

    ```
    cd /srv/svn
    svnadmin create repository1
    chown www-data.www-data -R repository1
    svnadmin create repository2
    chown www-data.www-data -R repository2
    svnadmin create repository3
    chown www-data.www-data -R repository3
    svnadmin create repository4
    chown www-data.www-data -R repository4
    ```

Ora sei pronto a usare il tuo nuovo repository subversion con account LDAP, accesso webdav e restrizioni personalizzate per utente/gruppo sulle directory.
