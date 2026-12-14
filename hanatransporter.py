# -*- coding: utf-8 -*-
from datetime import datetime
import sys, time, os, subprocess, re
import zipfile


def printHelp():
    print("                                                                                                                                                    ")    
    print("DESCRIPTION:                                                                                                                                        ")
    print(" The HANA Transporter can transport multiple repository packages from multiple source HANAs to multiple target HANAs.                               ")
    print(" The HANA Transporter can be executed from any server with the HANA client installed (i.e. it can but must not be the source or target server).     ")
    print(" This makes it flexible for automatization over the complete HANA landscape, e.g. with cron jobs.                                                   ")  
    print(" The HANA Transporter is intended for the case of                                                                                                   ")
    print(" - standalone HANA (since when there is no ABAP then there is no HTA available), and                                                                ")
    print(" - when there is more than one tenant involved for source and/or target (since then HALM won't work)                                                ")
    print("                                                                                                                                                    ")
    print(" 100% Human Developed Code!                                                                                                                         ")
    print("                                                                                                                                                    ")
    print("INPUT ARGUMENTS:                                                                                                                                    ")
    print("         *** SOURCE HOSTS and KEYS, PACKAGES, TARGET HOSTS and KEYS, VENDOR ***                                                                     ")
    print("         Prerequisite for external execution server: key pair between execution and source, e.g. execute this on execution                          ")
    print("                          ssh-keygen -t ed25519                                                                                                     ")  
    print("                          ssh-copy-id <source sid>adm@<source host>                                                                                 ")
    print(" -hss    source host(s), (comma seperated list of) source host(s), can be [1,10] number hosts, default ''                                           ")
    print(" -iss    source SID(s), (comma seperated list of) source SID(s), must have the same number entries as -hss, default ''                              ")
    print(" -kss    source DB user key(s), (comma seperated list of) hdbuserstore key(s) for the source(s), must be same number as -hss, default ''            ")
    print("         Note: if -hss and -kss has 3 entries, then -ps0, -ps1 and -ps2 must be filled, and the other -ps* must be left default                     ")
    print(" -ps0    packages from source #0, (comma seperated list of) package(s) to be transported (subpackages & content are included), default ''           ")
    print(" -ps1    packages from source #1, (comma seperated list of) package(s) to be transported (subpackages & content are included), default ''           ")
    print(" -ps2    packages from source #2, (comma seperated list of) package(s) to be transported (subpackages & content are included), default ''           ")
    print(" -ps3    packages from source #3, (comma seperated list of) package(s) to be transported (subpackages & content are included), default ''           ")
    print(" -ps4    packages from source #4, (comma seperated list of) package(s) to be transported (subpackages & content are included), default ''           ")
    print(" -ps5    packages from source #5, (comma seperated list of) package(s) to be transported (subpackages & content are included), default ''           ")
    print(" -ps6    packages from source #6, (comma seperated list of) package(s) to be transported (subpackages & content are included), default ''           ")
    print(" -ps7    packages from source #7, (comma seperated list of) package(s) to be transported (subpackages & content are included), default ''           ")
    print(" -ps8    packages from source #8, (comma seperated list of) package(s) to be transported (subpackages & content are included), default ''           ")
    print(" -ps9    packages from source #9, (comma seperated list of) package(s) to be transported (subpackages & content are included), default ''           ")
    print("         Note: These 3 source-target scenarios are possible                                                                                         ")
    print("               1. One source and multiple targets: Then the packages of the source are transported to all targets                                   ")
    print("               2. Multiple sources and one target: Then all packages of all sources are transported to the target                                   ")
    print("               3. # sources = # targets: Then the packages of the first source are transported to the first target,                                 ")
    print("                                              the packages of the second source are transported to the second target, and so on ...                 ")
    print(" -hts    target host(s), (comma seperated list of) source host(s), default ''                                                                       ")
    print(" -its    target SID(s), (comma seperated list of) target SID(s), must have the same number entries as -hts, default ''                              ")
    print(" -kts    target DB user key(s), (comma seperated list of) hdbuserstore key(s) for the target(s), must be same number as -hts, default ''            ")
    print("         Prerequisite for external target: key pair between source and target, e.g. execute this on source                                          ")
    print("                          ssh-keygen -t ed25519                                                                                                     ")  
    print("                          ssh-copy-id <target sid>adm@<target host>                                                                                 ")
    print(" -ve     vendor, the vendor to be used (if it doesn't already exist it will be created --> prerequisite: INIFILE ADMIN), default: default.com       ")
    print("         *** INPUT ***                                                                                                                              ")
    print(" -ff     flag file(s), a comma seperated list of full paths to files that contain input flags, each flag in a new line, all lines in the file that  ")
    print("         do not start with a flag (a minus) are considered comments,                                                    default: '' (not used)      ")
    print("         *** OUTPUT ***                                                                                                                             ")
    print(" -os     output sql [true/false], prints all crucial sql statements, default: false                                                                 ")
    print(" -od     output directory, full path of the folder where the log files will end up (if not exist it will be created),                               ")
    print("         default: '/tmp/hanatransporter_output'                                                                                                     ")
    print(" -or     output retention days, logs in the path specified with -od are only saved for this number of days, default: -1 (not used)                  ")
    print(" -so     standard out switch [true/false], true: write to std out, false: do not write to std out, default:  true                                   ")
    print(" -oc     output configuration [true/false], logs, in the emails send out, all parameters set by the flags and where the flags were                  ")
    print("         set, i.e. what flag filem(one of the files listed in -ff) or if it was set via a flag specified on the command line, default = false       ")
    print("         *** CLEANUP ***                                                                                                                            ")
    print(" -ca     clean all delivery units and files defined by the -hss, -iss, -kss, and ps* flags, before transport, default = true                        ")
    print("         *** EMAIL ***                                                                                                                              ")
    print(" -en     email notification, <receiver 1's email>,<receiver 2's email>,... default:          (not used)                                             ")
    print("         Note: If you recieve an email from this                                                                                                    ")
    print('                             echo "Text in email" | mailx -s "subject" <your email address>                                                         ')
    print("         then there is no need for any of the below -en* flags. Contact your Linux expert for more information.                                     ")
    print(" -enc    email client, to explicitly specify the email client (e.g mail, mailx, mutt, ...,), only useful if -en if used, default: mailx             ") 
    print(" -ens    sender's email, to explicitly specify sender's email address, only useful if -en if used, default:    (sender's email configured used)     ")
    print(" -enm    mail server, to explicitly specify mail server, only useful if -en is used, default:                  (mail server configured used)        ")
    print('         NOTE: For this to work you have to install the linux program "sendmail" and add a line similar to DSsmtp.intra.ourcompany.com in the file  ')
    print("               sendmail.cf in /etc/mail/, see https://www.systutorials.com/5167/sending-email-using-mailx-in-linux-through-internal-smtp/           ")
    print(" -as     always send email [true/false], true = an email is send out for each transport, false = only if something went wrong, default: false       ")
    print("         *** ADMIN ***                                                                                                                              ")
    print(" -vlh    virtual local host, if hanatransporter runs on a virtual host this has to be specified, default: '' (physical host is assumed)             ")
    print(" -ssl    turns on ssl certificate [true/false], makes it possible to use SAP HANA Transporter despite SSL, default: false                           ")                 
    print("                                                                                                                                                    ")
    print(" EXAMPLE:                                                                                                                                           ")
    print("  python hanatransporter.py -hss atgvmls7040 -iss chp -kss HANATRANSPORTERKEYCH4 -ps0 test_package_2 -hts atgvmls866 -its xsc -kts HANAIMPORTKEYXS4 ") 
    print("                            -ve thiscomp.com -or 1 -oc true -en christian.hansen01@sap.com -as true                                                 ")
    print("                                                                                                                                                    ")
    print("AUTHOR: Christian Hansen, NO AI!                                                                                                                    ")
    print("                                                                                                                                                    ")
    print("                                                                                                                                                    ")
    os._exit(1)
    
def printDisclaimer():
    print("                                                                                                                                       ")    
    print("ANY USAGE OF hanatransporter ASSUMES THAT YOU HAVE UNDERSTOOD AND AGREED THAT:                                                         ")
    print(" 1. hanatransporter is NOT SAP official software, so normal SAP support of hanatransporter cannot be assumed                           ")
    print(" 2. hanatransporter is open source                                                                                                     ") 
    print(' 3. hanatransporter is provided "as is"                                                                                                ')
    print(' 4. hanatransporter is to be used on "your own risk"                                                                                   ')
    print(" 5. hanatransporter is a one-man's hobby (developed, maintained and supported only during non-working hours)                           ")
    print(" 6  All hanatransporter documentations have to be read and understood before any usage:                                                ")
    print("     a) The hanatransporter.pdf file                                                                                                   ")
    print("     c) All output from executing                                                                                                      ")
    print("               python hanatransporter.py --help                                                                                        ")
    print(" 7. hanatransporter is not providing any recommendations, all flags shown in the documentation (see point 6.) are only examples        ")
    os._exit(1)

######################## CLASSES ##################################

class EmailSender:
    def __init__(self, emailClient, senderEmail, mailServer):
        self.emailClient = emailClient
        self.senderEmail = senderEmail
        self.mailServer = mailServer
    def printEmailSender(self):
        print("Email Client: ", self.emailClient, "  Sender Email: ", self.senderEmail, "  Mail Server: ", self.mailServer)    

class LogManager:
    def __init__(self, std_out, out_dir, SID, emailSender = "", db = ""):
        self.std_out = std_out
        self.out_dir = out_dir
        self.SID = SID
        self.emailSender = emailSender
        self.db = db

class DBManager:                                 
    def __init__(self, dbuserkey, host, sid, host_is_external, ssl, log_sql, logman, receiver_emails):
        self.key = dbuserkey
        self.host = host
        self.sid = sid
        self.external = host_is_external
        self.ssl = ssl
        self.log = log_sql        
        self.hdbsql_string = "hdbsql -e -ssltrustcert -sslcreatecert " if self.ssl else "hdbsql "
        ############ PING TEST ##############
        self.ping_db(logman, receiver_emails)
        ############ GET DB NAME ##############
        self.db_name = self.get_db_name(logman, receiver_emails)
        if not self.db_name:
            print("ERROR: Could not get DB NAME")
            os._exit(1)
    def ping_db(self, logman, error_emails):
        with open(os.devnull, 'w') as devnull:  # just to get no stdout in case HANA is offline
            try:
                output = try_execute_sql("select * from dummy", "\nERROR: Ping "+self.sid+" did not work.\n", self, logman, exit_on_fail = False, recieversEmail = error_emails)
                output = output.strip("\n").strip("|").strip(" ")
                if not output == 'X':
                    message = "CONNECTION ERROR: Something went wrong getting results from the SQL 'select * from dummy' from host "+self.host+" with key "+self.key+".\n"
                    log_with_emails(message, logman, error_emails)
                    os._exit(1)
            except:
                message = "CONNECTION ERROR: Something went wrong connecting to the host "+self.host+" with key "+self.key+". Check the key.\n"
                log_with_emails(message, logman, error_emails)
                os._exit(1)
    def get_db_name(self, logman, error_emails):
        output = ""
        with open(os.devnull, 'w') as devnull:  # just to get no stdout in case HANA is offline
            try:
                output = try_execute_sql("select DATABASE_NAME from SYS.M_DATABASE", "\nERROR: Get DATABASE_NAME did not work.\n", self, logman, exit_on_fail = False, recieversEmail = error_emails)
                output = output.strip("\n").strip("|").strip(" ")
            except:
                message = "CONNECTION ERROR: Something went wrong connecting to the host "+self.host+" with key "+self.key+". Check the key.\n"
                log_with_emails(message, logman, error_emails)
                os._exit(1)
        return output

class EmailNotification:
    def __init__(self, receiverEmails, emailClient, senderEmail, mailServer, SID):
        self.senderEmail = senderEmail
        self.emailClient = emailClient
        self.receiverEmails = receiverEmails
        self.mailServer = mailServer
        self.SID = SID
    def printEmailNotification(self):
        print("Email Client: ", self.emailClient)
        if self.senderEmail:
            print("Sender Email: ", self.senderEmail)
        else:
            print("Configured sender email will be used.")
        if self.mailServer:
            print("Mail Server: ", self.mailServer)
        else:
            print("Configured mail server will be used.")
        print("Reciever Emails: ", self.recieverEmails)

######################## FUNCTIONS ################################

def run_os_command(cmd, logman = None, error_emails = None, errorMessage = None, report_fail = True): 
    if sys.version_info[0] != 3:
        print("ERROR: Wrong Python version")
        os._exit(1)
    result = subprocess.run(cmd, shell=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.stderr.strip("\n") and report_fail:
        if not errorMessage:
            errorMessage = "ERROR: Tried to execute\n"+cmd+" \n Got following error:\n"+result.stderr
        if logman and error_emails:
            log_with_emails(errorMessage, logman, error_emails)
        elif logman:
            log(errorMessage, logman)
        else:
            print(errorMessage)
    return result.stdout.strip("\n")

def try_execute_sql(sql, errorlog, dbman, logman, exit_on_fail = True, recieversEmail = ""):
    out = ""
    try:
        if dbman.log:
            log(sql, logman)
        if dbman.external:
            out = subprocess.run(["ssh", dbman.sid+"adm@"+dbman.host, "bash -l -c '"+dbman.hdbsql_string+" -j -Q -A -a -x -quiet -U "+dbman.key+"'"], input=sql, capture_output=True, text=True, check=True)
        else:
            out = subprocess.run([dbman.hdbsql_string, "-j", "-Q", "-A", "-a", "-x", "-quiet", "-U", dbman.key], input=sql, capture_output=True, text=True, check=True)
    except subprocess.CalledProcessError as e:
        log_with_emails("CalledProcess ERROR: Could not execute\n\t"+sql+"\nERROR MESSAGE:\n"+e.stderr+"\n"+errorlog, logman, recieversEmail)
        if exit_on_fail:
            os._exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}")
        log_with_emails(f"Unexpected ERROR: Could not execute\n\t"+sql+"\nError message was written with pring only\n"+errorlog, logman, recieversEmail)
        if exit_on_fail:
            os._exit(1)
    return out.stdout

def is_integer(s):
    try:
        int(s)
        return True
    except ValueError:
        return False

def is_number(s):
    try:
        float(s)
        return True
    except ValueError:
        return False
    
def is_email(s):
    s = s.split('@')
    if not len(s) == 2:
        return False
    return '.' in s[1]

def get_sid():
    SID = run_os_command('echo $SAPSYSTEMNAME').upper()
    return SID

def checkHostConnection(connected_host, connected_sid, local_host, logman, receiver_emails):
    if connected_host != local_host:
        connection_execution = 'ssh -o ConnectTimeout=5 '+connected_sid.lower()+'adm@'+connected_host+' exit'
        errorMessage = "ERROR, something went wrong trying to connect with\n"+connection_execution
        errorMessage += "\nMake sure the key pair between execution host and connected host is set up properly."
        output = run_os_command(connection_execution, logman, receiver_emails, errorMessage)
        if output:
            errorMessage = "ERROR, something went wrong trying to connect with\n"+connection_execution+"\nHere is the output message: "+output+"\n"
            errorMessage += "Make sure the key pair between execution host and connected host is set up properly."
            log_with_emails(errorMessage, logman, receiver_emails)
            os._exit(1)
        return True # source host is external
    return False # source host is not external 

def checkUserKey(connected_key, connected_host, connected_sid, connected_host_is_external, logman, receiver_emails):
    try:                 #check if key exists
        command = "hdbuserstore LIST "+connected_key
        if connected_host_is_external:
            command = "ssh "+connected_sid+"adm@"+connected_host+" \"bash -l -c '"+command+"'\""
        key_environment = run_os_command(command, logman, receiver_emails)
        if "NOT FOUND" in key_environment:
            message = "ERROR, the key "+connected_key+" is not found in hdbuserstore by using following command:\n"+command
            log_with_emails(message, logman, receiver_emails)
            os._exit(1)
    except:
        message = "ERROR, the key "+connected_key+" is not found in hdbuserstore by using following command:\n"+command
        log_with_emails(message, logman, receiver_emails)
        os._exit(1)
    #also check if host in the environment of the connected_key is according to connected_host
    ENV = key_environment.split('\n')[1].replace('  ENV : ','').split(',')
    key_hosts = [env.split(':')[0].split('.')[0] for env in ENV]  #if full host name is specified in the Key, only the first part is used
    first_key_host = key_hosts[0]
    if first_key_host != connected_host:
        message = "ERROR, the key "+connected_key+" has the host name "+first_key_host+" in it's environment, but it is not the same as "+connected_host
        log_with_emails(message, logman, receiver_emails)
        os._exit(1) 

def createDeliveryUnit(package, vendor, dbman_source, logman, receiver_emails):
    delivery_unit_name = package.replace('.','_DOT_')+"_DU_"+dbman_source.db_name
    command = "regi create du "+delivery_unit_name+" --vendor="+vendor+" --key="+dbman_source.key
    if dbman_source.external:
        command = "ssh "+dbman_source.sid+"adm@"+dbman_source.host+" \"bash -l -c '"+command+"'\""
    report = run_os_command(command, logman, receiver_emails)
    if not "Created delivery unit" in report:
        message = "ERROR, something went wrong trying to create delivery unit with the command \n"+command+"\nThis was the output report: "+report
        log_with_emails(message, logman, receiver_emails)
        os._exit(1) 
    return delivery_unit_name

def deleteDeliveryUnit(package, vendor, dbman_source, logman, receiver_emails, exit_on_fail = True, report_failed_delete_du = True):
    delivery_unit_name = package.replace('.','_DOT_')+"_DU_"+dbman_source.db_name
    command = "regi delete du "+delivery_unit_name+" --vendor="+vendor+" --key="+dbman_source.key
    if dbman_source.external:
        command = "ssh "+dbman_source.sid+"adm@"+dbman_source.host+" \"bash -l -c '"+command+"'\""
    report = run_os_command(command, logman, receiver_emails, report_fail = report_failed_delete_du)
    if exit_on_fail and not "Deleted delivery unit" in report:
        message = "ERROR, something went wrong trying to delete delivery unit with the command \n"+command+"\nThis was the output report: "+report
        log_with_emails(message, logman, receiver_emails)
        os._exit(1) 

def assignPackageToDeliveryUnit(package, delivery_unit_name, vendor, dbman_source, logman, receiver_emails):
    command = "regi assign "+package+" "+delivery_unit_name+" --vendor="+vendor+" --key="+dbman_source.key
    if dbman_source.external:
        command = "ssh "+dbman_source.sid+"adm@"+dbman_source.host+" \"bash -l -c '"+command+"'\""
    report = run_os_command(command, logman, receiver_emails)
    if not "Updated package" in report:
        message = "ERROR, something went wrong trying to assign a package with the command \n"+command+"\nThis was the output report: "+report
        log_with_emails(message, logman, receiver_emails)
        os._exit(1) 

def unAssignPackage(package, vendor, dbman_source, logman, receiver_emails, exit_on_fail = True):
    command = "regi unassign "+package+" --vendor="+vendor+" --key="+dbman_source.key
    if dbman_source.external:
        command = "ssh "+dbman_source.sid+"adm@"+dbman_source.host+" \"bash -l -c '"+command+"'\""
    report = run_os_command(command, logman, receiver_emails)
    if exit_on_fail and not "Updated package" in report:
        message = "ERROR, something went wrong trying to unassign a package with the command \n"+command+"\nThis was the output report: "+report
        log_with_emails(message, logman, receiver_emails)
        os._exit(1) 

def exportDeliveryUnit(delivery_unit_name, dbman_source, clean_all, logman, receiver_emails):
    full_file_name = logman.out_dir+"/"+delivery_unit_name+".tgz"
    if clean_all:
        cleanExportedDeliveryUnit(full_file_name, dbman_source, logman, receiver_emails, exit_on_fail = False, report_failed_rm = False)
    command = "regi export du "+delivery_unit_name+" "+full_file_name+" --key="+dbman_source.key
    if dbman_source.external:
        command = "ssh "+dbman_source.sid+"adm@"+dbman_source.host+" \"bash -l -c '"+command+"'\""
    report = run_os_command(command, logman, receiver_emails)
    if not "Export successful" in report:
        message = "ERROR, something went wrong trying to export a delivery unit with the command \n"+command+"\nThis was the output report: "+report
        log_with_emails(message, logman, receiver_emails)
        os._exit(1) 
    return full_file_name

def cleanExportedDeliveryUnit(full_file_name, dbman_source, logman, receiver_emails, exit_on_fail = True, report_failed_rm = True):
    command = "rm "+full_file_name
    if dbman_source.external:
        command = "ssh "+dbman_source.sid+"adm@"+dbman_source.host+" \"bash -l -c '"+command+"'\""
    report = run_os_command(command, logman, receiver_emails, report_fail = report_failed_rm)
    if exit_on_fail and report != "":
        message = "ERROR, something went wrong trying to delete a file with the command \n"+command+"\nThis was the output report: "+report
        log_with_emails(message, logman, receiver_emails)
        os._exit(1) 

def sourceTargetScenario(source_hosts, target_hosts, logman, receiver_emails):
    source_target_scenario = 0
    nbr_sources = len(source_hosts)
    nbr_targets = len(target_hosts)
    if nbr_sources == 1:
        source_target_scenario = 1
    elif nbr_targets == 1:
        source_target_scenario = 2
    elif nbr_sources == nbr_targets:
        source_target_scenario = 3
    if source_target_scenario == 0:
        log_with_emails("ERROR: Something is wrong with number sources and/or targets. # sources = "+nbr_sources+", # targets = "+nbr_targets, logman, receiver_emails)
        os._exit(1)
    return source_target_scenario

def transport(package, full_file_name, dbman_source, dbman_target, logman, receiver_emails):
    ### IF TARGET HOST IS NOT THE SAME AS SOURCE HOST --> COPY THE DU FILE TO TARGET HOST ###
    full_file_name_at_target = copyDeliveryUnitFileToTarget(full_file_name, dbman_source, dbman_target, logman, receiver_emails)
    ### IMPORT THE PACKAGE IN THE TARGET ###
    importDeliveryUnitFileIntoTarget(full_file_name_at_target, dbman_target, logman, receiver_emails)
    log_with_emails("Transported package "+package+" from "+dbman_source.db_name+" to "+dbman_target.db_name, logman, receiver_emails)

def copyDeliveryUnitFileToTarget(full_file_name_at_source, dbman_source, dbman_target, logman, receiver_emails):
    ### IF TARGET HOST IS NOT THE SAME AS SOURCE HOST --> COPY THE DU FILE TO TARGET HOST ###
    if dbman_source.host != dbman_target.host: 
        target_directory = "/tmp/"   #ToDo input flag?
        file_name = full_file_name_at_source.split('/')[-1] 
        full_file_name_at_target = target_directory+file_name
        target_location = dbman_target.sid+"adm@"+dbman_target.host+":"+target_directory
        copy_command = "scp "+full_file_name_at_source+" "+target_location
        if dbman_source.external:
            copy_command = "ssh "+dbman_source.sid+"adm@"+dbman_source.host+" \"bash -l -c '"+copy_command+"'\""
        report = run_os_command(copy_command, logman, receiver_emails)
        if report != "":
            message = "ERROR, something went wrong trying to move a file with the command \n"+copy_command+"\nThis was the output report: "+report
            log_with_emails(message, logman, receiver_emails)
            os._exit(1)
        return full_file_name_at_target   #if target host is not the same as source host, then use the new location at target
    return full_file_name_at_source  #if target host is the same as source host, then use the original file name and location

def importDeliveryUnitFileIntoTarget(full_file_name_at_target, dbman_target, logman, receiver_emails):
    import_command = "regi import "+full_file_name_at_target+" --key="+dbman_target.key
    if dbman_target.external:
        import_command = "ssh "+dbman_target.sid+"adm@"+dbman_target.host+" \"bash -l -c '"+import_command+"'\""
    report = run_os_command(import_command, logman, receiver_emails)
    if "Import successful" not in report:
        message = "ERROR, something went wrong trying to import a DU with the command \n"+import_command+"\nThis was the output report: "+report
        log_with_emails(message, logman, receiver_emails)
        os._exit(1)
    
def checkAndConvertBooleanFlag(boolean, flagstring):     
    boolean = boolean.lower()
    if boolean not in ("false", "true"):
        print("INPUT ERROR: ", flagstring, " must be either 'true' or 'false'. Please see --help for more information.")
        os._exit(1)
    boolean = True if boolean == "true" else False
    return boolean
        
def checkIfAcceptedFlag(word):
    if not word in ["-h", "--help", "-d", "--disclaimer", "-hss", "-iss", "-kss", "-ps0", "-ps1", "-ps2", "-ps3", "-ps4", "-ps5", "-ps6", "-ps7", "-ps8", "-ps9", "-hts", "-its", "-kts", "-ve", "-ff", "-os", "-od", "-or", "-so", "-oc", "-ca", "-en", "-enc", "-ens", "-enm", "-as", "-vlh", "-ssl"]:
        print("INPUT ERROR: ", word, " is not one of the accepted input flags. Please see --help for more information.")
        os._exit(1)

def getParameterFromFile(flag, flag_string, flag_value, flag_file, flag_log, parameter):
    if flag == flag_string:
        parameter = flag_value
        flag_log[flag_string] = [flag_value, flag_file]
    return parameter

def getParameterListFromFile(flag, flag_string, flag_value, flag_file, flag_log, parameter, delimeter = ','):
    if flag == flag_string:
        parameter = [x for x in flag_value.split(delimeter)]
        flag_log[flag_string] = [flag_value, flag_file]
    return parameter

def getParameterFromCommandLine(sysargv, flag_string, flag_log, parameter):
    if flag_string in sysargv:
        flag_value = sysargv[sysargv.index(flag_string) + 1]
        parameter = flag_value
        flag_log[flag_string] = [flag_value, "command line"]
    return parameter

def getParameterListFromCommandLine(sysargv, flag_string, flag_log, parameter, delimeter = ','):
    if flag_string in sysargv:
        parameter = [x for x in sysargv[  sysargv.index(flag_string) + 1   ].split(delimeter)]
        flag_log[flag_string] = [','.join(parameter), "command line"]
    return parameter

def clean_output(minRetainedOutputDays, logman):
    path = logman.out_dir
    nFilesBefore = len([name for name in os.listdir(path) if os.path.isfile(os.path.join(path, name))])
    dummyout = run_os_command("find "+path+"/hanatransporterlog* -mtime +"+str(minRetainedOutputDays)+" -delete", logman)
    nFilesAfter = len([name for name in os.listdir(path) if os.path.isfile(os.path.join(path, name))])
    return nFilesBefore - nFilesAfter  

def log(message, logman, file_name = "", recieversEmail = ""):
    logMessage = '"'+message+'"' 
    if logman.emailSender:    
        logMessage = logMessage + " is sent to " + recieversEmail if recieversEmail else message
    if logman.std_out:
        print(logMessage)
    if file_name == "":
        file_name = "hanatransporterlog"
    logfile = open(logman.out_dir+"/"+file_name+"_"+datetime.now().strftime("%Y-%m-%d_%H-%M-%S"+".txt").replace(" ", "_"), "a")
    logfile.write(logMessage+"\n")   
    logfile.flush()
    logfile.close()
    if recieversEmail:
        if logman.emailSender:   #if -enc was specified as empty, then emailSender is None, so no emails will be send
            mailstring = 'echo "'+message.replace('"','')+'" | '+logman.emailSender.emailClient+' -s "hanatransporter: Potential Critical Situation(s) '+logman.db+"@"+logman.SID+'!" '
            if logman.emailSender.mailServer:
                mailstring += ' -S smtp=smtp://'+logman.emailSender.mailServer+' '
            if logman.emailSender.senderEmail:
                mailstring += ' -S from="'+logman.emailSender.senderEmail+'" '
            mailstring += recieversEmail
            dummyout = run_os_command(mailstring, logman)

def log_with_emails(message, logman, error_emails):
    if error_emails:
        for error_email in error_emails:
            log(message, logman, recieversEmail = error_email)
    else:
        log(message, logman)   

def get_key_info(dbuserkey, local_host, logman):
    try:
        key_environment = run_os_command('''hdbuserstore LIST '''+dbuserkey, logman) 
    except:
        log("ERROR, the key "+dbuserkey+" is not maintained in hdbuserstore.", logman)
        os._exit(1)
    if "NOT FOUND" in key_environment:
        log("ERROR, the key "+dbuserkey+" is not maintained in hdbuserstore.", logman)
        os._exit(1)
    key_environment = key_environment.split('\n')
    key_environment = [ke for ke in key_environment if ke and not ke == 'Operation succeed.']
    ENV = key_environment[1].replace('  ENV : ','').replace(';',',').split(',')
    key_hosts = [env.split(':')[0].split('.')[0] for env in ENV]  #if full host name is specified in the Key, only the first part is used
    DATABASE = ''
    if len(key_environment) == 4:   # if DATABASE is specified in the key, this will by used in the dbmanager (but if -dbs is specified, -dbs wins)
        DATABASE = key_environment[3].replace('  DATABASE: ','').replace(' ', '')
    if not local_host in key_hosts:
        print("ERROR, local host, ", local_host, ", should be one of the hosts specified for the key, ", dbuserkey, " (in case of virtual, please use -vlh, see --help for more info)")
        os._exit(1)
    return  [key_hosts, ENV, DATABASE]

def set_vendor(vendor, dbman, logman, error_emails):
    errorlog = "ERROR: Failed to get the already set vendor"
    vendor_set = try_execute_sql("select VALUE from PUBLIC.M_INIFILE_CONTENTS where KEY = 'content_vendor' and LAYER_NAME = 'SYSTEM'", errorlog, dbman, logman, recieversEmail = error_emails).strip('\n').strip(' ').strip('|').strip(' ')
    if vendor_set != vendor:
        sql_for_setting_vendor = "ALTER SYSTEM ALTER CONFIGURATION ('indexserver.ini', 'SYSTEM') SET ('repository', 'content_vendor') = '"+vendor+"' WITH RECONFIGURE"
        errorlog = "\nERROR: Since the parameter indexserver.ini -> [repository] -> content_vendor is not the same as requested by -ve: ("+vendor+"), hanatransporter tried to set it with\n"+sql_for_setting_vendor
        errorlog = "\nThis did not work, probably because of insufficient privilege. Make sure the user saved in the key "+dbman.key+" has INIFILE ADMIN, or set this parameter manually on HANA."
        try_execute_sql(sql_for_setting_vendor, errorlog, dbman, logman, recieversEmail = error_emails)
                
def main():    
    #####################  CHECK PYTHON VERSION ###########
    pythonversion = sys.version_info
    print("hanatransporter started on python ", str(pythonversion[0])+"."+str(pythonversion[1])+"."+str(pythonversion[2]))
    if pythonversion[0] != 2 and pythonversion[0] != 3:
        if sys.version_info[1] != 7:
            print("VERSION ERROR: hanatransporter is only supported for Python 2.7.x (for HANA 2 SPS05 and lower) and for Python 3.7.x (for HANA 2 SPS06 and higher). Did you maybe forget to log in as <sid>adm before executing this?")
            os._exit(1)

    #####################   DEFAULTS   ####################
    source_hosts = [''] # no default, must set at least one -hss
    source_sids = ['']  # no default, must be the same length as source_hosts
    source_keys = ['']  # no default, must set as same length as source_hosts
    packages0 = ['']    # no default, must set at least one -ps0 
    packages1 = ['']    # no default
    packages2 = ['']    # no default
    packages3 = ['']    # no default
    packages4 = ['']    # no default
    packages5 = ['']    # no default
    packages6 = ['']    # no default
    packages7 = ['']    # no default
    packages8 = ['']    # no default
    packages9 = ['']    # no default
    target_hosts = [''] # no default, must set
    target_sids = ['']  # no default, must set
    target_keys = ['']  # no default, must set
    vendor = "default.com" 
    receiver_emails = None
    email_client = 'mailx'   #default email client
    email_sender_address = ''
    mail_server = ''
    always_send = "false"
    ssl = "false"
    virtual_local_host = "" #default: assume physical local host
    std_out = "true" #print to std out
    out_config = "false"
    clean_all = "true"
    out_sql = "false"
    out_dir = "/tmp/hanatransporter_output"
    minRetainedOutputDays = -1  # by default do not clean up logs
    flag_files = []     #default: no configuration input file
    
    #####################  CHECK INPUT ARGUMENTS #################
    if len(sys.argv) == 1:
        print("INPUT ERROR: hanatransporter needs input arguments. Please see --help for more information.")
        os._exit(1) 
    if len(sys.argv) != 2 and len(sys.argv) % 2 == 0:
        print("INPUT ERROR: Wrong number of input arguments. Please see --help for more information.")
        os._exit(1)
    for i in range(len(sys.argv)):
        if i % 2 != 0:
            if sys.argv[i][0] != '-':
                print("INPUT ERROR: Every second argument has to be a flag, i.e. start with -. Please see --help for more information.")
                os._exit(1)    
    
    #####################   PRIMARY INPUT ARGUMENTS   ####################
    flag_log = {}
    for word in sys.argv:
        if word[0:1] == '-':
            checkIfAcceptedFlag(word)     
    if '-h' in sys.argv or '--help' in sys.argv:
        printHelp() 
    if '-d' in sys.argv or '--disclaimer' in sys.argv:
        printDisclaimer() 
    flag_files = getParameterListFromCommandLine(sys.argv, '-ff', flag_log, flag_files)
    if flag_files:
        print("In case of strange error messages, please make sure that the configuration file only contains ascii characters!")
     
    ############ CONFIGURATION FILE ###################
    for flag_file in flag_files:
        with open(flag_file, 'r') as fin:
            for line in fin:
                firstWord = line.strip(' ').split(' ')[0]  
                if firstWord[0:1] == '-':
                    checkIfAcceptedFlag(firstWord)
                    flagValue = line.strip(' ').split('"')[1].strip('\n').strip('\r') if line.strip(' ').split(' ')[1][0] == '"' else line.strip(' ').split(' ')[1].strip('\n').strip('\r')
                    source_hosts                        = getParameterListFromFile(firstWord, '-hss', flagValue, flag_file, flag_log, source_hosts)
                    source_sids                         = getParameterListFromFile(firstWord, '-iss', flagValue, flag_file, flag_log, source_sids)
                    source_keys                         = getParameterListFromFile(firstWord, '-kss', flagValue, flag_file, flag_log, source_keys)
                    packages0                           = getParameterListFromFile(firstWord, '-ps0', flagValue, flag_file, flag_log, packages0)
                    packages1                           = getParameterListFromFile(firstWord, '-ps1', flagValue, flag_file, flag_log, packages1)
                    packages2                           = getParameterListFromFile(firstWord, '-ps2', flagValue, flag_file, flag_log, packages2)
                    packages3                           = getParameterListFromFile(firstWord, '-ps3', flagValue, flag_file, flag_log, packages3)
                    packages4                           = getParameterListFromFile(firstWord, '-ps4', flagValue, flag_file, flag_log, packages4)
                    packages5                           = getParameterListFromFile(firstWord, '-ps5', flagValue, flag_file, flag_log, packages5)
                    packages6                           = getParameterListFromFile(firstWord, '-ps6', flagValue, flag_file, flag_log, packages6)
                    packages7                           = getParameterListFromFile(firstWord, '-ps7', flagValue, flag_file, flag_log, packages7)
                    packages8                           = getParameterListFromFile(firstWord, '-ps8', flagValue, flag_file, flag_log, packages8)
                    packages9                           = getParameterListFromFile(firstWord, '-ps9', flagValue, flag_file, flag_log, packages9)
                    target_hosts                        = getParameterListFromFile(firstWord, '-hts', flagValue, flag_file, flag_log, target_hosts)
                    target_sids                         = getParameterListFromFile(firstWord, '-its', flagValue, flag_file, flag_log, target_sids)
                    target_keys                         = getParameterListFromFile(firstWord, '-kts', flagValue, flag_file, flag_log, target_keys)
                    vendor                              = getParameterFromFile(firstWord, '-ve', flagValue, flag_file, flag_log, vendor)
                    receiver_emails                     = getParameterListFromFile(firstWord, '-en', flagValue, flag_file, flag_log, receiver_emails)
                    email_client                        = getParameterFromFile(firstWord, '-enc', flagValue, flag_file, flag_log, email_client)
                    email_sender_address                = getParameterFromFile(firstWord, '-ens', flagValue, flag_file, flag_log, email_sender_address)
                    mail_server                         = getParameterFromFile(firstWord, '-enm', flagValue, flag_file, flag_log, mail_server)
                    always_send                         = getParameterFromFile(firstWord, '-as', flagValue, flag_file, flag_log, always_send)
                    ssl                                 = getParameterFromFile(firstWord, '-ssl', flagValue, flag_file, flag_log, ssl)
                    virtual_local_host                  = getParameterFromFile(firstWord, '-vlh', flagValue, flag_file, flag_log, virtual_local_host)
                    std_out                             = getParameterFromFile(firstWord, '-so', flagValue, flag_file, flag_log, std_out)
                    out_config                          = getParameterFromFile(firstWord, '-oc', flagValue, flag_file, flag_log, out_config)
                    clean_all                           = getParameterFromFile(firstWord, '-ca', flagValue, flag_file, flag_log, clean_all)
                    out_sql                             = getParameterFromFile(firstWord, '-os', flagValue, flag_file, flag_log, out_sql)
                    out_dir                             = getParameterFromFile(firstWord, '-od', flagValue, flag_file, flag_log, out_dir)
                    minRetainedOutputDays               = getParameterFromFile(firstWord, '-or', flagValue, flag_file, flag_log, minRetainedOutputDays)
     
    #####################   INPUT ARGUMENTS (these would overwrite whats in the configuration file)  ####################
    source_hosts                        = getParameterListFromCommandLine(sys.argv, '-hss', flag_log, source_hosts)
    source_sids                         = getParameterListFromCommandLine(sys.argv, '-iss', flag_log, source_sids)
    source_keys                         = getParameterListFromCommandLine(sys.argv, '-kss', flag_log, source_keys)
    packages0                           = getParameterListFromCommandLine(sys.argv, '-ps0', flag_log, packages0)
    packages1                           = getParameterListFromCommandLine(sys.argv, '-ps1', flag_log, packages1)
    packages2                           = getParameterListFromCommandLine(sys.argv, '-ps2', flag_log, packages2)
    packages3                           = getParameterListFromCommandLine(sys.argv, '-ps3', flag_log, packages3)
    packages4                           = getParameterListFromCommandLine(sys.argv, '-ps4', flag_log, packages4)
    packages5                           = getParameterListFromCommandLine(sys.argv, '-ps5', flag_log, packages5)
    packages6                           = getParameterListFromCommandLine(sys.argv, '-ps6', flag_log, packages6)
    packages7                           = getParameterListFromCommandLine(sys.argv, '-ps7', flag_log, packages7)
    packages8                           = getParameterListFromCommandLine(sys.argv, '-ps8', flag_log, packages8)
    packages9                           = getParameterListFromCommandLine(sys.argv, '-ps9', flag_log, packages9)
    target_hosts                        = getParameterListFromCommandLine(sys.argv, '-hts', flag_log, target_hosts)
    target_sids                         = getParameterListFromCommandLine(sys.argv, '-its', flag_log, target_sids)
    target_keys                         = getParameterListFromCommandLine(sys.argv, '-kts', flag_log, target_keys)
    vendor                              = getParameterFromCommandLine(sys.argv, '-ve', flag_log, vendor)
    receiver_emails                     = getParameterListFromCommandLine(sys.argv, '-en', flag_log, receiver_emails) 
    email_client                        = getParameterFromCommandLine(sys.argv, '-enc', flag_log, email_client)
    email_sender_address                = getParameterFromCommandLine(sys.argv, '-ens', flag_log, email_sender_address)
    mail_server                         = getParameterFromCommandLine(sys.argv, '-enm', flag_log, mail_server)
    always_send                         = getParameterFromCommandLine(sys.argv, '-as', flag_log, always_send)
    ssl                                 = getParameterFromCommandLine(sys.argv, '-ssl', flag_log, ssl)
    virtual_local_host                  = getParameterFromCommandLine(sys.argv, '-vlh', flag_log, virtual_local_host)
    std_out                             = getParameterFromCommandLine(sys.argv, '-so', flag_log, std_out)
    out_config                          = getParameterFromCommandLine(sys.argv, '-oc', flag_log, out_config)
    clean_all                           = getParameterFromCommandLine(sys.argv, '-ca', flag_log, clean_all)
    out_sql                             = getParameterFromCommandLine(sys.argv, '-os', flag_log, out_sql)
    out_dir                             = getParameterFromCommandLine(sys.argv, '-od', flag_log, out_dir)
    minRetainedOutputDays               = getParameterFromCommandLine(sys.argv, '-or', flag_log, minRetainedOutputDays)

    ##### SYSTEM ID #############        
    SID = run_os_command('whoami').replace('\n','').replace('adm','').upper()
              
    ############# OUTPUT DIRECTORY #########
    out_dir = out_dir.replace(" ","_").replace(".","_")
    if out_dir and not os.path.exists(out_dir):
        os.makedirs(out_dir)

    ############ CHECK AND CONVERT INPUT PARAMETERS ################ 
    execution_string = " ".join(sys.argv)
    ### std_out, -so
    std_out = checkAndConvertBooleanFlag(std_out, "-so")
    ###### LOG MANAGER #######
    logman = LogManager(std_out, out_dir, SID) 
    ### out_config, -oc
    out_config = checkAndConvertBooleanFlag(out_config, "-oc")
    ### clean_all, -ca
    clean_all = checkAndConvertBooleanFlag(clean_all, "-ca")
    ### out_sql, -os
    out_sql = checkAndConvertBooleanFlag(out_sql, "-os")
    ### source_hosts, -hss
    if len(source_hosts) < 1 or len(source_hosts) > 10:
        log("INPUT ERROR: -hss must be between [1,10] number entries. Please see --help for more information.", logman)
        os._exit(1)
    ### source_sids, -iss
    if len(source_sids) != len(source_hosts):
        log("INPUT ERROR: Number of entries of -iss must be the same as number of entries of -hss. Please see --help for more information.", logman)
        os._exit(1)
    ### source_keys, -kss
    if len(source_keys) != len(source_hosts):
        log("INPUT ERROR: Number of entries of -kss must be the same as number of entries of -hss. Please see --help for more information.", logman)
        os._exit(1)
    ### packages0, -ps0
    package_collections = []
    if len(packages0) == 0:
        log("INPUT ERROR: You must provide at least one transportation package with -ps0. Please see --help for more information.", logman)
        os._exit(1)
    package_collections.append(packages0)
    ### packages1, -ps1
    if len(source_hosts) >= 1 and len(packages1) == 0:
        log("INPUT ERROR: You must provide at least one transportation package with -ps1 since -hss has > 1 entries. Please see --help for more information.", logman)
        os._exit(1)
    package_collections.append(packages1)
    ### packages2, -ps2
    if len(source_hosts) >= 2 and len(packages2) == 0:
        log("INPUT ERROR: You must provide at least one transportation package with -ps2 since -hss has > 2 entries. Please see --help for more information.", logman)
        os._exit(1)
    package_collections.append(packages2)
    ### packages3, -ps3
    if len(source_hosts) >= 3 and len(packages3) == 0:
        log("INPUT ERROR: You must provide at least one transportation package with -ps3 since -hss has > 3 entries. Please see --help for more information.", logman)
        os._exit(1)
    package_collections.append(packages3)
    ### packages4, -ps4
    if len(source_hosts) >= 4 and len(packages4) == 0:
        log("INPUT ERROR: You must provide at least one transportation package with -ps4 since -hss has > 4 entries. Please see --help for more information.", logman)
        os._exit(1)
    package_collections.append(packages4)
    ### packages5, -ps5
    if len(source_hosts) >= 5 and len(packages5) == 0:
        log("INPUT ERROR: You must provide at least one transportation package with -ps5 since -hss has > 5 entries. Please see --help for more information.", logman)
        os._exit(1)
    package_collections.append(packages5)
    ### packages6, -ps6
    if len(source_hosts) >= 6 and len(packages6) == 0:
        log("INPUT ERROR: You must provide at least one transportation package with -ps6 since -hss has > 6 entries. Please see --help for more information.", logman)
        os._exit(1)
    package_collections.append(packages6)
    ### packages7, -ps7
    if len(source_hosts) >= 7 and len(packages7) == 0:
        log("INPUT ERROR: You must provide at least one transportation package with -ps7 since -hss has > 7 entries. Please see --help for more information.", logman)
        os._exit(1)
    package_collections.append(packages7)
    ### packages8, -ps8
    if len(source_hosts) >= 8 and len(packages8) == 0:
        log("INPUT ERROR: You must provide at least one transportation package with -ps8 since -hss has > 8 entries. Please see --help for more information.", logman)
        os._exit(1)
    package_collections.append(packages8)
    ### packages9, -ps9
    if len(source_hosts) >= 9 and len(packages9) == 0:
        log("INPUT ERROR: You must provide at least one transportation package with -ps9 since -hss has > 9 entries. Please see --help for more information.", logman)
        os._exit(1)
    package_collections.append(packages9)
    ### target_hosts, -hts
    if len(source_hosts) == 1 and len(target_hosts) < 1:
        log("INPUT ERROR: -hts must have at least one entry. Please see --help for more information.", logman)
        os._exit(1)
    if len(source_hosts) > 1 and (len(target_hosts) != 1 and len(target_hosts) != len(source_hosts)):
        log("INPUT ERROR: If -hss has multiple entries, number entries of -hts must either be one or the same number of entries as -hss. Please see --help for more information.", logman)
        os._exit(1)
    ### target_sids, -its
    if len(target_sids) != len(target_hosts):
        log("INPUT ERROR: Number of entries of -its must be the same as number of entries of -hts. Please see --help for more information.", logman)
        os._exit(1)
    ### target_keys, -kts
    if len(target_keys) != len(target_hosts):
        log("INPUT ERROR: Number of entries of -kts must be the same as number of entries of -hts. Please see --help for more information.", logman)
        os._exit(1)
    ### vendor, -ve         (nothing to check)
    ### receiver_emails, -en
    if receiver_emails:
        if any(not is_email(element) for element in receiver_emails):
            log("INPUT ERROR: some element(s) of -en is/are not email(s). Please see --help for more information.", logman)
            os._exit(1)
    ### email_client, -enc
    if email_client:  
        if email_client not in ['mailx', 'mail', 'mutt']:
            print("INPUT WARNING: The -enc flag does not specify any of the email clients mailx, mail, or mutt. If you are using an email client that can send emails with the command ")
            print('               <message> | <client> -s "<subject>" \n please let me know.')
            os._exit(1)
    emailSender = None
    if email_client:
        emailSender = EmailSender(email_client, '', '')   #Default we assume -ens and -enm are left empty as default, then configured sender email and server are used
        logman.emailSender = emailSender
    ### email_sender_address, -ens
    if email_sender_address:
        if not is_email(email_sender_address):
            print("INPUT ERROR: The flag -ens must be a valid email. Please see --help for more information.")
            os._exit(1) 
        logman.emailSender.senderEmail = email_sender_address
    ### mail_server, -enm
    if mail_server:
        logman.emailSender.mailServer = mail_server
    ### always_send, -as
    always_send = checkAndConvertBooleanFlag(always_send, "-as")
    ### ssl, -ssl
    ssl = checkAndConvertBooleanFlag(ssl, "-ssl")
    ### minRetainedOutputDays, -or
    if not is_integer(minRetainedOutputDays):
        log_with_emails("INPUT ERROR: -or must be an integer. Please see --help for more information.", logman, receiver_emails)
        os._exit(1)
    minRetainedOutputDays = int(minRetainedOutputDays)

    ############# EMAIL NOTIFICATION ##############
    if receiver_emails:
        global emailNotification
        emailNotification = EmailNotification(receiver_emails, email_client, email_sender_address, mail_server, SID)

    ############ GET LOCAL HOST, i.e. HOST of EXECUTION SERVER ##########
    local_host = run_os_command("hostname").replace('\n','') if virtual_local_host == "" else virtual_local_host 
    local_host = local_host.replace(' ', '')  
    if not is_integer(local_host.split('.')[0]):    #first check that it is not an IP address
        local_host = local_host.split('.')[0]       #if full host name is specified in the local host (or virtual host), only the first part is used

    ################ START #################
    source_target_scenario = sourceTargetScenario(source_hosts, target_hosts, logman, receiver_emails)
    source_host_number = 0
    for source_host, source_sid, source_key in zip(source_hosts, source_sids, source_keys):
        source_host_is_external = checkHostConnection(source_host, source_sid, local_host, logman, receiver_emails)
        checkUserKey(source_key, source_host, source_sid, source_host_is_external, logman, receiver_emails)
        ############# SQL MANAGER of SOURCE ##############
        dbman_source = DBManager(source_key, source_host, source_sid, source_host_is_external, ssl, out_sql, logman, receiver_emails)
        ########## VENDOR ##############
        set_vendor(vendor, dbman_source, logman, receiver_emails)
        ########## FOR ALL PACKAGES (in the order provided by -pa) ##############
        packages = package_collections[source_host_number]
        for package in packages:
            if clean_all:   # if -ca = true and in case this package was already transported, remove delivery and file
                unAssignPackage(package, vendor, dbman_source, logman, receiver_emails, exit_on_fail = False)
                deleteDeliveryUnit(package, vendor, dbman_source, logman, receiver_emails, exit_on_fail = False, report_failed_delete_du = False)
            ### CREATE A DELIVERY UNIT FOR THE PACKAGE ###
            delivery_unit_name = createDeliveryUnit(package, vendor, dbman_source, logman, receiver_emails)
            ### ASSIGN THE PACKAGE TO THE DELIVERY UNIT ###
            assignPackageToDeliveryUnit(package, delivery_unit_name, vendor, dbman_source, logman, receiver_emails)
            ### EXPORT THIS DELIVERY UNIT TO A FILE ###
            full_file_name = exportDeliveryUnit(delivery_unit_name, dbman_source, clean_all, logman, receiver_emails)
            ### IF source_target_scenario = 1. One source and multiple targets  or  2. Multiple sources and one target  --> LOOP OVER ALL TARGETS
            if source_target_scenario == 1 or source_target_scenario == 2:
                for target_host, target_sid, target_key in zip(target_hosts, target_sids, target_keys):
                    target_host_is_external = checkHostConnection(target_host, target_sid, local_host, logman, receiver_emails)
                    checkUserKey(target_key, target_host, target_sid, target_host_is_external, logman, receiver_emails)
                    ############# SQL MANAGER of target ##############
                    dbman_target = DBManager(target_key, target_host, target_sid, target_host_is_external, ssl, out_sql, logman, receiver_emails)
                    ### transport and import all packages of current source
                    transport(package, full_file_name, dbman_source, dbman_target, logman, receiver_emails)
            # IF source_target_scenario = 3. # sources = # targets: --> PAIR SOURCES AND TARGETS
            elif source_target_scenario == 3: 
                target_host = target_hosts[source_host_number]
                target_sid = target_sids[source_host_number]
                target_key = target_keys[source_host_number]
                target_host_is_external = checkHostConnection(target_host, target_sid, local_host, logman, receiver_emails)
                checkUserKey(target_key, target_host, target_sid, target_host_is_external, logman, receiver_emails)
                ############# SQL MANAGER of target ##############
                dbman_target = DBManager(target_key, target_host, target_sid, target_host_is_external, ssl, out_sql, logman, receiver_emails)
                ### transport and import all packages of current source
                transport(package, full_file_name, dbman_source, dbman_target, logman, receiver_emails) 
            else:
                log_with_emails("ERROR: Something is wrong with number sources and/or targets. source_target_scenario = "+source_target_scenario, logman, receiver_emails)
                os._exit(1)
            if clean_all:
                unAssignPackage(package, vendor, dbman_source, logman, receiver_emails)
                deleteDeliveryUnit(package, vendor, dbman_source, logman, receiver_emails)
                cleanExportedDeliveryUnit(full_file_name, dbman_source, logman, receiver_emails)
        source_host_number += 1

    ###### CLEANING OF hanatransporter LOGS #####
    if minRetainedOutputDays >= 0:
        nCleaned = clean_output(minRetainedOutputDays, logman)
        message = str(nCleaned)+" hanatransporter log files were removed (based on the flag -or)"
        log(message, logman)

          
              
if __name__ == '__main__':
    main()
                        

