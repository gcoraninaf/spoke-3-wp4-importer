/*M!999999\- enable the sandbox mode */ 
-- MariaDB dump 10.19  Distrib 10.11.14-MariaDB, for debian-linux-gnu (x86_64)
--
-- Host: localhost    Database: datamodel_spoke3
-- ------------------------------------------------------
-- Server version	10.11.14-MariaDB-0+deb12u2

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `destination`
--

DROP TABLE IF EXISTS `destination`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `destination` (
  `id` mediumint(9) NOT NULL AUTO_INCREMENT,
  `host` varchar(255) NOT NULL,
  `port` smallint(5) unsigned NOT NULL,
  `user` varchar(255) NOT NULL,
  `password` varchar(255) NOT NULL,
  `schema_name` varchar(255) NOT NULL,
  `table_name` varchar(255) NOT NULL,
  `dir_name` varchar(255) NOT NULL,
  `rse` varchar(255) DEFAULT NULL,
  `did_scope` varchar(255) DEFAULT NULL,
  `comment` text DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=116 DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `destination`
--

LOCK TABLES `destination` WRITE;
/*!40000 ALTER TABLE `destination` DISABLE KEYS */;
INSERT INTO `destination` VALUES
(99,'destination_ip','destination_port_as_an_integer', 'PostgreSQL_user','PostgreSQL_password','spoke3','warning','warning','Rucio_RSE','Rucio_scope',NULL),
(100,'destination_ip','destination_port_as_an_integer','PostgreSQL_user','PostgreSQL_password','fermi','photon','photon','Rucio_RSE','Rucio_scope',NULL),
(101,'destination_ip','destination_port_as_an_integer','PostgreSQL_user','PostgreSQL_password','fermi','spacecraft','spacecraft','Rucio_RSE','Rucio_scope',NULL),
(102,'destination_ip','destination_port_as_an_integer','PostgreSQL_user','PostgreSQL_password','gaia','CompleteSource','CompleteSource','Rucio_RSE','Rucio_scope',NULL),
(103,'destination_ip','destination_port_as_an_integer','PostgreSQL_user','PostgreSQL_password','gaia','AstroElementary','AstroElementary','Rucio_RSE','Rucio_scope',NULL),
(104,'destination_ip','destination_port_as_an_integer','PostgreSQL_user','PostgreSQL_password','gaia','CrossMatch','CrossMatch','Rucio_RSE','Rucio_scope',NULL);
/*!40000 ALTER TABLE `destination` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `mainKey`
--

DROP TABLE IF EXISTS `mainKey`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `mainKey` (
  `id` mediumint(9) NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `key_value` varchar(255) NOT NULL,
  `dest_id` mediumint(9) NOT NULL,
  `comment` text DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`),
  KEY `dest_id` (`dest_id`),
  CONSTRAINT `mainKey_destination_key` FOREIGN KEY (`dest_id`) REFERENCES `destination` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=19 DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `mainKey`
--

LOCK TABLES `mainKey` WRITE;
/*!40000 ALTER TABLE `mainKey` DISABLE KEYS */;
INSERT INTO `mainKey` VALUES
(8,'warning','NONE',99,NULL),
(9,'Photon','photon',100,NULL),
(10,'Spacecraft','spacecraft',101,NULL),
(11,'Complete Source','CompleteSource',102,NULL),
(12,'Astro Elementary','AstroElementary',103,NULL),
(13,'Cross Match','Match',104,NULL);
/*!40000 ALTER TABLE `mainKey` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `mapping`
--

DROP TABLE IF EXISTS `mapping`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `mapping` (
  `id` mediumint(9) NOT NULL AUTO_INCREMENT,
  `column_name` varchar(255) NOT NULL,
  `column_type` varchar(255) NOT NULL,
  `key_hdu` smallint(6) NOT NULL DEFAULT 0,
  `key_one` varchar(255) NOT NULL,
  `key_two` varchar(255) DEFAULT NULL,
  `mandatory` tinyint(1) NOT NULL DEFAULT 0,
  `dest_id` mediumint(9) NOT NULL,
  `comment` text DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `dest_id_column_name` (`dest_id`,`column_name`),
  CONSTRAINT `mapping_destination_key` FOREIGN KEY (`dest_id`) REFERENCES `destination` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=420 DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `mapping`
--

LOCK TABLES `mapping` WRITE;
/*!40000 ALTER TABLE `mapping` DISABLE KEYS */;
INSERT INTO `mapping` VALUES
(113,'NAXIS_HDU0','smallint(6)',0,'NAXIS','NAXIS',0,100,NULL),
(114,'EXTEND','tinyint(1)',0,'EXTEND','EXTEND',0,100,NULL),
(115,'CHECKSUM_HDU0','varchar(32)',0,'CHECKSUM','CHECKSUM',0,100,NULL),
(116,'TELESCOP','varchar(8)',0,'TELESCOP','TELESCOP',0,100,NULL),
(117,'INSTRUME','varchar(8)',0,'INSTRUME','INSTRUME',0,100,NULL),
(118,'EQUINOX','float',0,'EQUINOX','EQUINOX',0,100,NULL),
(119,'RADECSYS','varchar(8)',0,'RADECSYS','RADECSYS',0,100,NULL),
(120,'DATE','timestamp',0,'DATE','DATE',0,100,NULL),
(121,'DATE_OBS','timestamp(4)',0,'DATE-OBS','DATE-OBS',0,100,NULL),
(122,'DATE_END','timestamp(4)',0,'DATE-END','DATE-END',0,100,NULL),
(123,'TSTART','float',0,'TSTART','TSTART',0,100,NULL),
(124,'TSTOP','float',0,'TSTOP','TSTOP',0,100,NULL),
(125,'TIMEUNIT','varchar(8)',0,'TIMEUNIT','TIMEUNIT',0,100,NULL),
(126,'TIMEZERO','float',0,'TIMEZERO','TIMEZERO',0,100,NULL),
(127,'TIMESYS','varchar(8)',0,'TIMESYS','TIMESYS',0,100,NULL),
(128,'TIMEREF','varchar(8)',0,'TIMEREF','TIMEREF',0,100,NULL),
(129,'CLOCKAPP','tinyint(1)',0,'CLOCKAPP','CLOCKAPP',0,100,NULL),
(130,'GPS_OUT','tinyint(1)',0,'GPS_OUT','GPS_OUT',0,100,NULL),
(131,'MJDREFI','float',0,'MJDREFI','MJDREFI',0,100,NULL),
(132,'MJDREFF','float',0,'MJDREFF','MJDREFF',0,100,NULL),
(133,'OBSERVER','varchar(255)',0,'OBSERVER','OBSERVER',0,100,NULL),
(134,'FILENAME','varchar(255)',0,'FILENAME','FILENAME',0,100,NULL),
(135,'ORIGIN','varchar(32)',0,'ORIGIN','ORIGIN',0,100,NULL),
(136,'CREATOR','varchar(255)',0,'CREATOR','CREATOR',0,100,NULL),
(137,'VERSION','varchar(8)',0,'VERSION','VERSION',0,100,NULL),
(138,'PROC_VER','smallint(6)',0,'PROC_VER','PROC_VER',0,100,NULL),
(139,'DATASUM_HDU0','varchar(32)',0,'DATASUM','DATASUM',0,100,NULL),
(140,'NAXIS_HDU1','smallint(6)',1,'NAXIS','NAXIS',0,100,NULL),
(141,'NAXIS1_HDU1','smallint(6)',1,'NAXIS1','NAXIS1',0,100,NULL),
(142,'NAXIS2_HDU1','smallint(6)',1,'NAXIS2','NAXIS2',0,100,NULL),
(143,'PCOUNT_HDU1','smallint(6)',1,'PCOUNT','PCOUNT',0,100,NULL),
(144,'GCOUNT_HDU1','smallint(6)',1,'GCOUNT','GCOUNT',0,100,NULL),
(145,'CHECKSUM_HDU1','varchar(32)',1,'CHECKSUM','CHECKSUM',0,100,NULL),
(146,'DATASUM_HDU1','varchar(32)',1,'DATASUM','DATASUM',0,100,NULL),
(147,'EXTNAME_HDU1','varchar(32)',1,'EXTNAME','EXTNAME',0,100,NULL),
(148,'HDUCLASS_HDU1','varchar(32)',1,'HDUCLASS','HDUCLASS',0,100,NULL),
(149,'HDUCLASS1_HDU1','varchar(32)',1,'HDUCLAS1','HDUCLAS1',0,100,NULL),
(150,'HDUCLASS2_HDU1','varchar(32)',1,'HDUCLAS2','HDUCLAS2',0,100,NULL),
(151,'PASS_VER','varchar(255)',1,'PASS_VER','PASS_VER',0,100,NULL),
(152,'NDIFRSP','smallint(6)',1,'NDIFRSP','NDIFRSP',0,100,NULL),
(153,'DIFRSP0_HDU1','varchar(32)',1,'DIFRSP0','DIFRSP0',0,100,NULL),
(154,'DIFRSP1_HDU1','varchar(32)',1,'DIFRSP1','DIFRSP1',0,100,NULL),
(155,'DIFRSP2_HDU1','varchar(32)',1,'DIFRSP2','DIFRSP2',0,100,NULL),
(156,'DIFRSP3_HDU1','varchar(32)',1,'DIFRSP3','DIFRSP3',0,100,NULL),
(157,'DIFRSP4_HDU1','varchar(32)',1,'DIFRSP4','DIFRSP4',0,100,NULL),
(159,'DSTYP1_HDU1','varchar(32)',1,'DSTYP1','DSTYP1',0,100,NULL),
(160,'DSUNI1_HDU1','varchar(16)',1,'DSUNI1','DSUNI1',0,100,NULL),
(161,'DSVAL1_HDU1','varchar(32)',1,'DSVAL1','DSVAL1',0,100,NULL),
(162,'DSREF1_HDU1','varchar(32)',1,'DSREF1','DSREF1',0,100,NULL),
(163,'DSTYP2_HDU1','varchar(32)',1,'DSTYP2','DSTYP2',0,100,NULL),
(164,'DSUNI2_HDU1','varchar(16)',1,'DSUNI2','DSUNI2',0,100,NULL),
(165,'DSVAL2_HDU1','varchar(32)',1,'DSVAL2','DSVAL2',0,100,NULL),
(166,'NDSKEYS','smallint(6)',1,'NDSKEYS','NDSKEYS',0,100,NULL),
(167,'NAXIS_HDU2','smallint(6)',2,'NAXIS','NAXIS',0,100,NULL),
(168,'NAXIS1_HDU2','smallint(6)',2,'NAXIS1','NAXIS1',0,100,NULL),
(169,'NAXIS2_HDU2','smallint(6)',2,'NAXIS2','NAXIS2',0,100,NULL),
(170,'PCOUNT_HDU2','smallint(6)',2,'PCOUNT','PCOUNT',0,100,NULL),
(171,'GCOUNT_HDU2','smallint(6)',2,'GCOUNT','GCOUNT',0,100,NULL),
(172,'CHECKSUM_HDU2','varchar(32)',2,'CHECKSUM','CHECKSUM',0,100,NULL),
(173,'DATASUM_HDU2','varchar(32)',2,'DATASUM','DATASUM',0,100,NULL),
(174,'EXTNAME_HDU2','varchar(32)',2,'EXTNAME','EXTNAME',0,100,NULL),
(175,'HDUCLASS_HDU2','varchar(32)',2,'HDUCLASS','HDUCLASS',0,100,NULL),
(176,'HDUCLASS1_HDU2','varchar(32)',2,'HDUCLAS1','HDUCLAS1',0,100,NULL),
(177,'HDUCLASS2_HDU2','varchar(32)',2,'HDUCLAS2','HDUCLAS2',0,100,NULL),
(178,'ONTIME','float',2,'ONTIME','ONTIME',0,100,NULL),
(179,'TELAPSE','float',2,'TELAPSE','TELAPSE',0,100,NULL),
(180,'EXTVER_HDU2','smallint(6)',2,'EXTVER','EXTVER',0,100,NULL),
(181,'NAXIS_HDU0','smallint(6)',0,'NAXIS','NAXIS',0,101,NULL),
(182,'EXTEND','tinyint(1)',0,'EXTEND','EXTEND',0,101,NULL),
(183,'CHECKSUM_HDU0','varchar(32)',0,'CHECKSUM','CHECKSUM',0,101,NULL),
(184,'DATASUM_HDU0','varchar(32)',0,'DATASUM','DATASUM',0,101,NULL),
(185,'TELESCOP','varchar(8)',0,'TELESCOP','TELESCOP',0,101,NULL),
(186,'INSTRUME','varchar(8)',0,'INSTRUME','INSTRUME',0,101,NULL),
(187,'EQUINOX','float',0,'EQUINOX','EQUINOX',0,101,NULL),
(188,'RADECSYS','varchar(8)',0,'RADECSYS','RADECSYS',0,101,NULL),
(189,'DATE','timestamp',0,'DATE','DATE',0,101,NULL),
(190,'DATE_OBS','timestamp(4)',0,'DATE-OBS','DATE-OBS',0,101,NULL),
(191,'DATE_END','timestamp(4)',0,'DATE-END','DATE-END',0,101,NULL),
(192,'TSTART','float',0,'TSTART','TSTART',0,101,NULL),
(193,'TSTOP','float',0,'TSTOP','TSTOP',0,101,NULL),
(194,'TIMESYS','varchar(8)',0,'TIMESYS','TIMESYS',0,101,NULL),
(195,'TIMEUNIT','varchar(8)',0,'TIMEUNIT','TIMEUNIT',0,101,NULL),
(196,'GPS_OUT','tinyint(1)',0,'GPS_OUT','GPS_OUT',0,101,NULL),
(197,'MJDREFI','float',0,'MJDREFI','MJDREFI',0,101,NULL),
(198,'MJDREFF','float',0,'MJDREFF','MJDREFF',0,101,NULL),
(199,'OBSERVER','varchar(255)',0,'OBSERVER','OBSERVER',0,101,NULL),
(200,'FILENAME','varchar(255)',0,'FILENAME','FILENAME',0,101,NULL),
(201,'ORIGIN','varchar(32)',0,'ORIGIN','ORIGIN',0,101,NULL),
(202,'CREATOR','varchar(255)',0,'CREATOR','CREATOR',0,101,NULL),
(203,'VERSION','varchar(8)',0,'VERSION','VERSION',0,101,NULL),
(204,'PROC_VER','smallint(6)',0,'PROC_VER','PROC_VER',0,101,NULL),
(205,'NAXIS_HDU1','smallint(6)',1,'NAXIS','NAXIS',0,101,NULL),
(206,'NAXIS1_HDU1','smallint(6)',1,'NAXIS1','NAXIS1',0,101,NULL),
(207,'NAXIS2_HDU1','smallint(6)',1,'NAXIS2','NAXIS2',0,101,NULL),
(208,'PCOUNT_HDU1','smallint(6)',1,'PCOUNT','PCOUNT',0,101,NULL),
(209,'GCOUNT_HDU1','smallint(6)',1,'GCOUNT','GCOUNT',0,101,NULL),
(210,'CHECKSUM_HDU1','varchar(32)',1,'CHECKSUM','CHECKSUM',0,101,NULL),
(211,'DATASUM_HDU1','varchar(32)',1,'DATASUM','DATASUM',0,101,NULL),
(212,'EXTNAME_HDU1','varchar(32)',1,'EXTNAME','EXTNAME',0,101,NULL),
(213,'TIMEZERO','float',1,'TIMEZERO','TIMEZERO',0,101,NULL),
(214,'TIMEREF','varchar(8)',1,'TIMEREF','TIMEREF',0,101,NULL),
(215,'TASSIGN','varchar(16)',1,'TASSIGN','TASSIGN',0,101,NULL),
(216,'CLOCKAPP','tinyint(1)',1,'CLOCKAPP','CLOCKAPP',0,101,NULL),
(217,'EXTVER','smallint(6)',1,'EXTVER','EXTVER',0,101,NULL),
(218,'SOURCE_ID','bigint(19)',0,'SourceId',NULL,1,102,NULL),
(219,'ALPHA','float',0,'Alpha',NULL,0,102,NULL),
(220,'ALPHA_STAR_ERROR','float',0,'AlphaStarError',NULL,0,102,NULL),
(221,'DELTA','float',0,'Delta',NULL,0,102,NULL),
(222,'DELTA_ERROR','float',0,'DeltaError',NULL,0,102,NULL),
(223,'MU_ALPHA_STAR','float',0,'MuAlphaStar',NULL,0,102,NULL),
(224,'MU_ALPHA_STAR_ERROR','float',0,'MuAlphaStarError',NULL,0,102,NULL),
(225,'MU_DELTA','float',0,'MuDelta',NULL,0,102,NULL),
(226,'MU_DELTA_ERROR','float',0,'MuDeltaError',NULL,0,102,NULL),
(227,'NU_EFF_USED_IN_ASTROMETRY','float',0,'NuEffUsedInAstrometry',NULL,0,102,NULL),
(228,'RADIAL_VELOCITY','float',0,'RadialVelocity',NULL,0,102,NULL),
(229,'RADIAL_VELOCITY_ERROR','float',0,'RadialVelocityError',NULL,0,102,NULL),
(230,'VARPI','float',0,'Varpi',NULL,0,102,NULL),
(231,'VARPI_ERROR','float',0,'VarpiError',NULL,0,102,NULL),
(232,'TRANSIT_ID','bigint(19)',0,'TransitId',NULL,1,103,NULL),
(233,'AC_WIN_COORD','longtext',0,'AcWinCoord',NULL,0,103,NULL),
(234,'DISTANCE','smallint(5)',0,'Distance',NULL,0,104,NULL),
(235,'FLAGS','tinyint(2)',0,'Flags',NULL,0,104,NULL),
(236,'HEAL_PIX_FOV','int(9)',0,'HealPixFov',NULL,0,104,NULL),
(237,'SOLUTION_ID','bigint(19)',0,'SolutionId',NULL,1,104,NULL),
(238,'SOURCE_ID','bigint(19)',0,'SourceId',NULL,1,104,NULL),
(239,'TRANSIT_ID','bigint(19)',0,'TransitId',NULL,1,104,NULL),
(240,'GMEAN_FLUX_MEAN','float',0,'FluxMean','GMean',0,102,NULL),
(241,'GMEAN_FLUX_ERROR','float',0,'FluxErr','GMean',0,102,NULL),
(242,'GCLASS','smallint(5)',0,'GClass',NULL,0,103,NULL),
(243,'GMAG','int(9)',0,'GMag',NULL,0,103,NULL),
(244,'OBJECT_TYPE','smallint(5)',0,'ObjectType',NULL,0,103,NULL),
(245,'HEAL_PIX_FOV','int(9)',0,'HealPixFov',NULL,0,103,NULL),
(246,'OBSERVING_TIME','longtext',0,'ObservingTime',NULL,0,103,NULL),
(247,'TRANSIT_TIME','timestamp',0,'utc',NULL,0,103,'NULL');
/*!40000 ALTER TABLE `mapping` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-10-29 10:10:48