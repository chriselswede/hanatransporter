# HANATransporter #
A house keeping script for SAP HANA
---

### DESCRIPTION:  
HANATransporter helps to automatize transports of repository packages in SAP HANA landscapes.
The HANA Transporter can transport multiple repository packages from multiple source HANAs to multiple target HANAs.
The HANA Transporter can be executed from any server with the HANA client installed (i.e. it can but must not be the source or target server).
This makes it flexible for automatization over the complete HANA landscape, e.g. with cron jobs.
The HANA Transporter is intended for the case of
- standalone HANA (since when there is no ABAP then there is no HTA available), and
- when there is more than one tenant involved for source and/or target (since then HALM won't work)  
                                                                                                                                                    
    100% Human Developed Code!


### DISCLAIMER:  
ANY USAGE OF HANATRANSPORTER ASSUMES THAT YOU HAVE UNDERSTOOD AND AGREED THAT:
1. HANATransporter is NOT SAP official software, so normal SAP support of HANACleaner cannot be assumed 
2. HANATransporter is open source 
3. HANATransporter is provided "as is" 
4. HANATransporter is to be used on "your own risk" 
5. HANATransporter is a one-man's hobby; developed, maintained and supported only during non-working hours  
6. HANATransporter expects "default" HANA environment with no modifications done in the .bashrc or other files
7. All HANATransporter documentations have to be read and understood before any usage:
* The .pdf file hanatransporter.pdf
* All output from executing    `python hanatransporter.py --help`  
9. HANATransporter is not providing any recommendations, all flags shown in the documentation (see point 6.) are only examples

   For recommendations see SAP HANA Administration Workshops or other documentation, like e.g. SAP Note [2400024](https://launchpad.support.sap.com/#/notes/=2400024)
